/** Contract of the façade kit. Pure data: no browser, no three.js. Metres, +X east, +Y up, -Z north. */
export type Mat = /* roads and heaps by the river (kit/river.ts) */ 'setts' | 'sand' | 'grass' | 'cloth' | 'bronze' | 'limestone' | 'limestoneAshlar' | 'plaster' | 'brick' | 'zinc' | 'slate' | 'tile' | 'terracotta' | 'iron' | 'paintedWood' | 'oak' | 'glass' | 'gilt' | 'canvas' | 'awning' | 'leather' | 'marble' | 'granite' | 'sign' | 'posters' | 'flag';
export type Lod = 0 | 1 | 2;
export type P2 = [number, number];
export type V3 = [number, number, number];
export type RGB = [number, number, number];
/** uv in plain metres (signs: 0..1 over the panel, see SignQuad). color: rgb tint (linear), a 255 = clean and open, low = sooty, sheltered. */
export interface Mesh { material: Mat; position: Float32Array; normal: Float32Array; uv: Float32Array; color: Uint8Array; index: Uint32Array; /** stone and plaster: metres along and up the front, and the number of its soot map (-1 none) */ soil?: Float32Array; /** blinds: way to the rolled-up place, hour */ roll?: Float32Array }
/** Repeated part: draw `partMesh(part)` with these column-major 4x4 matrices; tint (rgb linear, a cleanliness) multiplies the vertex colour. */
export interface Instances { part: string; material: Mat; matrices: Float32Array; tints: Float32Array }
/**
 * All windows of a building in one mesh. uv 0..1 over the window.
 * room = (random 0..1, width m, height m, kind). kind: 0 dwelling, 1 shop, 2 café, 3 stair; +8 = a bare hole (no pane in front: open leaf or a shop's back plane), draw no reflection.
 * drape = (curtain kind, amount 0..1, warm/cool 0..1, 0). curtain kind: 0 none, 1 net on the lower part, 2 side drapes, 3 drawn, 4 blind from the top.
 */
export interface Rooms { position: Float32Array; normal: Float32Array; uv: Float32Array; room: Float32Array; drape: Float32Array; index: Uint32Array }
/** Lettering: `count` vertices from `vertex` in the 'sign' mesh, uv 0..1 until remapped into an atlas by `mapSigns`. */
export interface SignQuad { text: string; style: SignStyle; w: number; h: number; vertex: number; count: number; /** never read from close by: small letters will do */ far: boolean; /** pixels a metre, if not the usual */ px?: number }
export type SignStyle = 'fascia' | 'fasciaGilt' | 'street' | 'number' | 'wall' | 'glass' | 'board' | 'crest' | 'gable';
export interface Anchor { kind: 'awning' | 'table' | 'lamp' | 'door' | 'pot'; p: V3; n: P2; w?: number; text?: string; /** trade of a room to walk into */ room?: string; trade?: Trade; /** narrower than the trade, from the shop's name: shirts, trunks, shoes */ sells?: string; closed?: boolean; /** middle of the shop door, metres from p to the right seen from outside */ door?: number; awn?: boolean; /** carriage door: metres of house behind it when it stands open, else 0 */ yard?: number; /** height of its leaves */ leaf?: number }
export interface Built { meshes: Mesh[]; instances: Instances[]; rooms: Rooms | null; signs: SignQuad[]; anchors: Anchor[]; soots: import('./soot.ts').SootMap[]; triangles: number }

export type Type = 'old' | 'stone18' | 'restoration' | 'haussmann' | 'late' | 'shed' | 'place';
/** a pavilion of the Place des Vosges: poly[0] -> poly[1] is its front */
export interface Place { kind: 'plain' | 'royal'; depth: number; bays?: number; /** the walk is open to the street at its left or right end */ ends?: [boolean, boolean]; /** the walk turns a corner at this end (0 left, 1 right) */ cell?: 0 | 1; /** which vaults carry a lantern */ odd?: number }
export type Trade = 'bakery' | 'wine' | 'grocer' | 'draper' | 'hatter' | 'butcher' | 'tobacco' | 'chemist' | 'ironmonger' | 'cafe' | 'furniture' | 'watch' | 'tailor' | 'laundry' | 'books';
export interface Unit {
  kind: 'shop' | 'cafe' | 'door' | 'porte' | 'window' | 'blank' | /** tall glazed stone arch of a big store */ 'arch';
  /** width share or metres; default by kind */ w?: number;
  name?: string; trade?: Trade; paint?: RGB; /** letters on the panes, one for each window */ glass?: string[]; /** words of the board hung out over the street */ hang?: string; /** small boards on the wall beside a door, one above the other */ notes?: string[]; /** a modelled room stands behind the glass: leave the back open */ open?: boolean; /** when that room has its lamps lit, if not the whole evening: opens, closes (src/game/rooms, HOURS) */ hours?: [number, number]; awning?: number; /** shutters up: closed */ closed?: boolean; gilt?: boolean; /** second stripe of the awning; null = plain canvas */ stripe?: RGB | null; /** a glazed half-storey under the same dark front, as big stores had */ entresol?: boolean; /** low zinc-roofed front standing out over the pavement, with a parapet for the sign */ marquee?: boolean; /** letters on that parapet */ parapet?: string; /** round-headed door */ round?: boolean; /** a mansion's gate: courses of cut stone at its sides and a shelf over it */ rustic?: boolean; /** a tall window behind iron bars */ bars?: boolean; /** false: the carriage door is always shut */ yard?: boolean; /** a room to walk into: no goods, no door leaf, no back; the game fills it */ room?: boolean; /** where the shop door stands along the front, 0 left to 1 right */ doorAt?: number; /** width of the shop door */ doorW?: number;
}
export interface Edge { kind: 'street' | 'party' | 'yard'; units?: Unit[]; /** no windows above the shops between these metres of the front */ clear?: [number, number]; /** a front in a side street where nobody rides: never finer than level 1 */ far?: boolean; bays?: number; /** street name plate */ plate?: string; number?: string; /** painted advert on a bare party wall */ advert?: string; /** height above which that wall can be seen */ bare?: number; /** the wall stands open to the street: posters at its foot */ bills?: boolean; /** height of what stands against the wall, at eight places along it (0 open ground) */ against?: number[]; /** no windows */ blank?: boolean; /** a way through a bare side wall into a yard */ hole?: import('./wall.ts').Opening; /** letters on the balcony or wall of a storey */ boards?: { text: string; storey: number; /** height of the board, and its foot below the floor: a big shop's bands */ h?: number; drop?: number }[]; /** painted boards standing on the roof: middle along the front (0 to 1), width, height, foot above the eaves */ roofBoards?: { text: string; at: number; w: number; h: number; y: number }[]; /** iron and glass bow window on these bays (counted from the left) */ bow?: number[]; /** letters in an iron frame on the roof */ crest?: string; /** chimney blocks standing across the roof behind this front */ stacks?: number; /** domed corner turret (rounded corners only) */ dome?: 'ribbed' | 'lantern' }
/** changes to one storey above the ground floor; anything left out keeps the type's own */
export interface StoreyTweak { h?: number; w?: number; wh?: number; hood?: 'none' | 'shelf' | 'cornice' | 'pediment' | 'arc'; shutters?: 'wall' | 'folded' | 'none'; balcony?: 'run' | 'single' | 'none'; course?: 'none' | 'string' | 'band' | 'cornice' | 'main'; head?: 'flat' | 'seg' | 'round'; paint?: RGB; attic?: boolean; surround?: 'none' | 'band' | 'moulded' | 'eared'; /** reveal */ depth?: number; /** how dark this storey's shutters have gone: 1 fresh paint */ shade?: number; /** flat columns between the bays; neighbouring storeys share one order */ pilasters?: boolean; rows?: number }
export interface Spec { /** windows from this storey up (0 = the first above the shops) are never finer than level 1 */ thin?: number;
  /** plan, either winding; edge i runs poly[i] -> poly[i+1] */ poly: P2[];
  edges: Edge[];
  type: Type;
  base?: number;
  /** floors above the ground floor, without the roof storey */ floors?: number;
  /** wall-head height in metres; storeys are stretched to it */ height?: number;
  wall?: Mat; tint?: RGB; shutters?: RGB | null; joinery?: RGB; soot?: number;
  rail?: number; roof?: 'mansard' | 'pitch' | 'flat'; roofMat?: Mat; dormers?: boolean; /** flat = square window with a lead slab, arched = zinc hood */ dormer?: 'flat' | 'arched'; chimneys?: number;
  /** throws no shadow of its own: houses far across the river */ mute?: boolean; storeys?: StoreyTweak[]; groundH?: number; stack?: RGB; /** washing, flowers and cages at the windows; 1 is usual */ life?: number;
  lean?: number; place?: Place; /** a church or great house modelled by hand (landmark.ts); front = the two ends of its street front, left first as seen from the street */ landmark?: { kind: 'temple' | 'church' | 'sully' | 'gervais' | 'rampart' | 'sens' | 'fontaine' | 'halle' | 'arsenal' | 'soubise' | 'clisson' | 'enfants' | 'republique' | 'cirque' | 'tournelles' | 'nazareth' | 'blancs'; front: [P2, P2]; /** its door is a real opening: the leaves belong to the room behind (game/rooms) */ open?: boolean };
  /** pieces of one particular old house (great.ts) */ great?: import('./great.ts').Great;
  /** a far house whose shop signs can still be read across the square */ lettered?: boolean;
}
