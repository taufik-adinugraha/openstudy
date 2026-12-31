// Blue and orange as the lessons on models use them: how much of a place is orange, or how sure a model is of orange, as a colour.
import * as THREE from "three";
import { lin } from "./road-look.js";

export const BLUE = lin("#2C7BD6"), ORANGE = lin("#F08A32"), EVEN = lin("#5E7480");
export const tint = (share, C = new THREE.Color()) => C.copy(EVEN).lerp(share > 0.5 ? ORANGE : BLUE, Math.abs(share - 0.5) ** 0.7 * 2 ** 0.7);
export const over = (x) => { const c = 1.35; return x >= 1 ? 1 : 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };       // comes up a little too far, then settles
