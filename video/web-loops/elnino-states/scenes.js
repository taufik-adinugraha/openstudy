/* elnino-states: two silent 10-second web loops from one render, for the El Niño page's explainer (cases/el-nino-rice/web,
 * ElNinoExplainer: the Pacific along the equator, a normal year against an El Niño year, with a switch):
 *   0 to 10 s   a normal year: rain clouds over Indonesia;
 *   10 to 20 s  an El Niño year: the warm water across the central and eastern Pacific, and the rain clouds out over it.
 * render-all.sh cuts the render at frame 300 (10 s) into the two clips. The camera, the clouds and the rain clouds' churn are the
 * same in both, so the page can cross-fade from one to the other in place.
 *
 * Cut from the El Niño video's own globe (video/cases/elnino/scenes.body1.js, "3 · from the Pacific to the paddy", the scene of
 * line reach.2, 206.5 to 227.1 s of that video: "Normally, air rises and rains over the warm sea around Indonesia. In an El Niño
 * year, the warm water and the rising air drift east, and Indonesia dries."): the real Earth (NASA Blue Marble), clouds at 0.45,
 * the cluster of rain clouds at 116°E, 2°S, 13° across (normal), moved to 170°E, 16° across (El Niño), and NOAA's measured sea
 * warmth for 25 to 31 October 2026 against the whole tropics' average that week (the video's texture t-sst26r; visuals.py).
 * Changed for the web, and nothing else: no words, numbers, keys, credits, subtitles or brand mark (the page carries the credit);
 * the two states held still instead of the drift between them, so each loops; in the normal year the sea's warmth is left off (the
 * video lays 2026's warmth faintly under its "Normally" too, which a normal year does not have); the sea's warmth kept to the
 * tropics, the band its baseline is taken over (visuals.py), so warm patches off Japan and Tasmania are not read as El Niño's; the
 * camera at the video's own end point for this scene (camLon 166) but a little further out and south (3.8 Earth radii, 3°S),
 * swaying 162 to 170, so the rain over Indonesia, the rain out at 170°E and the warm tongue east of the date line are all in view,
 * and the globe centred (no text beside it). Every motion repeats exactly every 10 s: the camera sways on a cosine and the rain
 * clouds churn on one. Deterministic only: no clock, no Math.random, no callbacks.
 */
(function () {
  const V = window.V, tl = V.tl;
  const P = 10, T = V.S.total;                           // two loops of 10 s
  if (Math.abs(T - 2 * P) > 1e-6) throw new Error("story.json total must be " + 2 * P + " s");
  const D3 = V.d3(), SP = D3.space;
  // the globe's own pieces, as the El Niño video sets them up (scenes.js.head): no region boxes, the sea's warmth, the rain clouds
  SP.regions = [];
  SP.drape = { tex: "t-sst26r", k: 0, gain: 1.0, swath: 0 };
  SP.land = 0;
  SP.storm = { lon: 116, lat: -2, r: 13, k: 1, seed: 3.1 };
  D3.sat.on = 0;

  const LON0 = 162, LON1 = 170;
  tl.set(SP, { on: 1, rot: 0, lookR: 0, chase: 0, fov: 30, shiftX: 0, shiftY: 0, camLat: -3, camDist: 3.8, camLon: LON0,
    sunLon: 168, sunLat: 4, clouds: 0.45, cloudShift: 0 }, 0);
  for (let k = 0; k * P < T; k++) {
    const t0 = k * P;
    // the camera sways 8 degrees of longitude east and back; the rain clouds churn a little and back
    tl.fromTo(SP, { camLon: LON0 }, { camLon: LON1, duration: P / 2, ease: "sine.inOut", immediateRender: false }, t0);
    tl.fromTo(SP, { camLon: LON1 }, { camLon: LON0, duration: P / 2, ease: "sine.inOut", immediateRender: false }, t0 + P / 2);
    tl.fromTo(SP.storm, { seed: 3.1 }, { seed: 3.22, duration: P / 2, ease: "sine.inOut", immediateRender: false }, t0);
    tl.fromTo(SP.storm, { seed: 3.22 }, { seed: 3.1, duration: P / 2, ease: "sine.inOut", immediateRender: false }, t0 + P / 2);
  }
  // the El Niño year, from frame 300 (10 s; set just before, between frames 299 and 300): the warm water, the rain clouds over it
  tl.set(SP.storm, { lon: 170, r: 16 }, P - 0.01);
  tl.set(SP.drape, { k: 1 }, P - 0.01);

  V.finish();
})();
