#!/usr/bin/env python3
"""Turn the ONNX Model Zoo's MNIST network into the weights file the networks lesson runs.

The lesson's digit demo (/learn/networks/#digits) runs a small convolutional network that
was trained by others: the "MNIST" model of the ONNX Model Zoo (MIT licence), trained in
CNTK on the 60,000 MNIST training digits. This script reads that file with the standard
library alone (a minimal protobuf reader, below), checks it is the file we expect and has
the layers we expect, and writes

    src/data/digit-cnn.json        the six weight tensors, float32, base64
    tools/cnn-check/test-vector.json   the model's own sample input and output

Nothing is retrained and no number is changed. check.mjs then runs our JavaScript engine
on the sample and on the MNIST test set.

    python3 openstudy/tools/cnn-check/build.py [folder holding mnist-12.tar.gz]

With no folder it downloads the archive (26 kB) to a temporary one.
"""
from __future__ import annotations

import base64, hashlib, json, struct, sys, tarfile, tempfile, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "src" / "data" / "digit-cnn.json"
URL = "https://github.com/onnx/models/raw/main/validated/vision/classification/mnist/model/mnist-12.tar.gz"
PAGE = "https://github.com/onnx/models/tree/main/validated/vision/classification/mnist"
SHA256 = "5c688690f8bacf667d4c2074af5ad0646ca328d7ab03eccf944a65b320171bdd"   # of mnist-12.onnx


def varint(b, i):
    v = s = 0
    while True:
        c = b[i]; i += 1; v |= (c & 0x7F) << s; s += 7
        if c < 0x80:
            return v, i


def fields(b):
    i = 0
    while i < len(b):
        key, i = varint(b, i); f, w = key >> 3, key & 7
        if w == 0: v, i = varint(b, i)
        elif w == 1: v = b[i:i + 8]; i += 8
        elif w == 2: n, i = varint(b, i); v = b[i:i + n]; i += n
        elif w == 5: v = b[i:i + 4]; i += 4
        else: raise ValueError(f"wire type {w}")
        yield f, w, v


def ints(v, w):
    if w == 0:
        return [v]
    out, i = [], 0
    while i < len(v):
        x, i = varint(v, i); out.append(x)
    return out


def tensor(b):
    """An ONNX TensorProto: dims (1), data_type (2), float_data (4), name (8), raw_data (9)."""
    t = dict(dims=[], name="", floats=[], raw=b"", dtype=0)
    for f, w, v in fields(b):
        if f == 1: t["dims"] += ints(v, w)
        elif f == 2: t["dtype"] = v
        elif f == 4: t["floats"] += list(struct.unpack(f"<{len(v) // 4}f", v)) if w == 2 else [struct.unpack("<f", v)[0]]
        elif f == 8: t["name"] = v.decode()
        elif f == 9: t["raw"] = v
    if t["raw"] and t["dtype"] == 1:
        t["floats"] = list(struct.unpack(f"<{len(t['raw']) // 4}f", t["raw"]))
    return t


def node(b):
    n = dict(op="", attrs={})
    for f, w, v in fields(b):
        if f == 4: n["op"] = v.decode()
        elif f == 5:
            name, vals, s = "", [], None
            for g, gw, gv in fields(v):
                if g == 1: name = gv.decode()
                elif g == 4: s = gv.decode()
                elif g == 8: vals += ints(gv, gw)
            n["attrs"][name] = vals or s
    return n


def read_model(raw):
    graph = next(v for f, w, v in fields(raw) if f == 7)
    nodes, init = [], {}
    for f, w, v in fields(graph):
        if f == 1: nodes.append(node(v))
        elif f == 5:
            t = tensor(v); init[t["name"]] = t
    return nodes, init


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
    arc = folder / "mnist-12.tar.gz"
    if not arc.exists():
        print(f"  downloading {URL}")
        urllib.request.urlretrieve(URL, arc)
    with tarfile.open(arc) as tf:
        get = lambda name: tf.extractfile(f"mnist-12/{name}").read()
        raw, tin, tout = get("mnist-12.onnx"), get("test_data_set_0/input_0.pb"), get("test_data_set_0/output_0.pb")
    sha = hashlib.sha256(raw).hexdigest()
    if sha != SHA256:
        raise SystemExit(f"  not the file we expect: sha256 {sha}")

    nodes, init = read_model(raw)
    ops = [n["op"] for n in nodes]
    want = ["Conv", "Add", "Relu", "MaxPool", "Conv", "Add", "Relu", "MaxPool", "Reshape", "Reshape", "MatMul", "Add"]
    if ops != want:
        raise SystemExit(f"  unexpected layers: {ops}")
    convs = [n for n in nodes if n["op"] == "Conv"]; pools = [n for n in nodes if n["op"] == "MaxPool"]
    assert all(c["attrs"]["kernel_shape"] == [5, 5] and c["attrs"]["strides"] == [1, 1] and c["attrs"]["auto_pad"] == "SAME_UPPER" for c in convs)
    assert [p["attrs"]["kernel_shape"] for p in pools] == [[2, 2], [3, 3]] and [p["attrs"]["strides"] for p in pools] == [[2, 2], [3, 3]]
    shapes = {"Parameter5": [8, 1, 5, 5], "Parameter6": [8, 1, 1], "Parameter87": [16, 8, 5, 5], "Parameter88": [16, 1, 1],
              "Parameter193": [16, 4, 4, 10], "Parameter194": [1, 10]}
    for k, s in shapes.items():
        assert init[k]["dims"] == s, (k, init[k]["dims"])
    b64 = lambda k: base64.b64encode(struct.pack(f"<{len(init[k]['floats'])}f", *init[k]["floats"])).decode()
    n_par = sum(len(init[k]["floats"]) for k in shapes)
    doc = {
        "source": {"name": "MNIST (mnist-12), ONNX Model Zoo", "page": PAGE, "licence": "MIT", "sha256": SHA256,
                   "trained_on": "MNIST, 60,000 handwritten digits", "trained_with": "CNTK", "published_test_error": 0.011},
        "parameters": n_par,
        # input 28x28 -> 8 filters of 5x5, padded -> ReLU -> largest of each 2x2 -> 16 filters of 5x5 over
        # the 8 maps, padded -> ReLU -> largest of each 3x3 (rows and columns 0..11) -> 256 numbers -> 10 scores
        "layout": {"input": [28, 28], "conv1": [8, 28, 28], "pool1": [8, 14, 14], "conv2": [16, 14, 14], "pool2": [16, 4, 4], "out": 10},
        "weights": {"c1w": b64("Parameter5"), "c1b": b64("Parameter6"), "c2w": b64("Parameter87"), "c2b": b64("Parameter88"),
                    "dw": b64("Parameter193"), "db": b64("Parameter194")},
    }
    OUT.write_text(json.dumps(doc, indent=1) + "\n")
    x, y = tensor(tin), tensor(tout)
    assert x["dims"] == [1, 1, 28, 28] and y["dims"] == [1, 10]
    (HERE / "test-vector.json").write_text(json.dumps({"from": "mnist-12/test_data_set_0", "input": [round(v, 9) for v in x["floats"]],
                                                       "output": [round(v, 6) for v in y["floats"]]}) + "\n")
    print(f"  [digit-cnn] {n_par} weights -> {OUT.relative_to(HERE.parents[2])} ({OUT.stat().st_size} bytes); "
          f"sample: input max {max(x['floats']):.3f}, answer {max(range(10), key=lambda k: y['floats'][k])}")


if __name__ == "__main__":
    main()
