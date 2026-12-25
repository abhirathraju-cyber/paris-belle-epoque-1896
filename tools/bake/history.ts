/**
 * What the data cannot say: the edge of the play area, and what stood in 1896 where the ground was cleared later.
 * Outlines were read off the Vasserot plans (1810-36), the 1906 IGN sheet and IGN air photographs of 1950-65, all in Lambert-93, at 0.25 to 0.5 m a pixel.
 * Local metres [x, z]. See docs/DATA.md for how sure each one is.
 */
import type { P, Ring } from './geo.ts';
const px = (ox: number, oz: number, k: number, s: string): Ring => s.split(' ').map(q => { const [a, b] = q.split(',').map(Number); return [a / k + ox, b / k + oz] as P; });
const B = (s: string) => px(-1400, -1150, 4, s), J = (s: string) => px(-1150, -330, 4, s), M = (s: string) => px(-750, -1450, 3.5, s), G = (s: string) => px(-20, 0, 6, s), L = (s: string) => px(0, 0, 1, s);

/** the ground a rider can reach, out to the far pavement of the edge streets */
export const BOUNDARY: Ring = L('-1650,-440 -1660,-540 -1580,-560 -1560,-620 -1458,-837 -1404,-1000 -1335,-1163 -1297,-1264 -1221,-1460 -1138,-1678 -1105,-1815 -1080,-1835 -985,-1790 -810,-1742 -624,-1703 -500,-1668 -470,-1700 -420,-1690 -340,-1650 -147,-1742 -60,-1772 -72,-1728 20,-1555 65,-1470 80,-1420 172,-1170 235,-1080 290,-1010 305,-885 285,-756 170,-480 135,-405 118,-254 104,-180 72,-75 110,-40 108,10 125,85 185,150 140,250 105,262 45,205 35,215 -10,350 -90,590 -150,765 -195,790 -284,722 -375,612 -500,470 -572,370 -585,250 -520,218 -620,112 -756,22 -829,-15 -895,-50 -1030,-125 -1179,-205 -1350,-310 -1517,-400 -1612,-440');

export interface Lost { id: string; ring: Ring; /** height to the eaves, metres */ h: [number, number]; period: 1 | 2 | 3; kind?: 'plots' | 'hall' | 'solid'; year?: number; roof?: 'tile' | 'zinc' | 'glass'; why: string; }
const slum = { h: [12, 18] as [number, number], period: 1 as const };
export const LOST: Lost[] = [
  // Beaubourg: pulled down 1934-39 (unhealthy block 1) and in the 1970s (Quartier de l'Horloge)
  { id: 'horloge-n', ring: B('768,95 1275,318 1195,590 1110,712 880,630 612,520 700,200'), ...slum, why: 'Vasserot plots; the 1950 photograph still shows most of them' },
  { id: 'horloge-m', ring: B('600,545 800,612 1098,730 1050,812 585,605'), ...slum, why: 'Vasserot, 1950 photograph' },
  { id: 'horloge-s', ring: B('572,622 1038,832 968,950 512,788'), ...slum, why: 'Vasserot, 1950 photograph' },
  { id: 'beaubourg-1', ring: B('500,805 955,972 905,1095 865,1160 450,985'), ...slum, why: 'Vasserot' }, { id: 'beaubourg-2', ring: B('445,1015 850,1172 825,1195 432,1070'), ...slum, why: 'Vasserot' },
  { id: 'beaubourg-3', ring: B('425,1085 820,1212 755,1310 390,1205'), ...slum, why: 'Vasserot' }, { id: 'beaubourg-4', ring: B('380,1235 710,1325 650,1520 615,1590 305,1470'), ...slum, why: 'Vasserot' },
  { id: 'beaubourg-5', ring: B('728,1332 985,1445 945,1640 655,1515'), ...slum, why: 'Vasserot' }, { id: 'beaubourg-6', ring: B('650,1530 935,1655 890,1790 800,1745 632,1600'), ...slum, why: 'Vasserot' },
  { id: 'beaubourg-7', ring: B('925,1118 1010,1160 940,1400 770,1318'), ...slum, why: 'Vasserot' }, { id: 'beaubourg-8', ring: B('965,985 1040,1030 1030,1120 925,1085'), ...slum, why: 'Vasserot' },
  { id: 'merri-n', ring: [[-1290.0, -758.7], [-1253.0, -739.7], [-1267.5, -718.7], [-1288.0, -728.0], [-1317.5, -683.0], [-1331.7, -689.2], [-1312.5, -720.0], [-1300.0, -743.3]], ...slum, why: 'Vasserot; now Place Igor-Stravinsky' }, { id: 'merri-m', ring: [[-1285.0, -723.8], [-1268.0, -713.3], [-1299.7, -669.2], [-1315.5, -680.0]], ...slum, why: 'Vasserot; now Place Igor-Stravinsky' },
  // Unhealthy block 16, between Saint-Gervais and Saint-Paul: pulled down 1941-46 and after
  { id: 'gervais-s', ring: J('205,240 255,275 420,365 505,405 445,600 122,378'), ...slum, why: 'Vasserot; ground cleared in the 1950 photograph' },
  { id: 'hdv-w', ring: J('455,635 740,770 670,840 590,815 445,690'), ...slum, why: 'Vasserot, and built up on the 1906 sheet' },
  { id: 'hdv-m', ring: J('735,788 1335,1105 1300,1190 1010,1030 705,850'), ...slum, why: 'Vasserot, and built up on the 1906 sheet' },
  { id: 'asnier-e', ring: J('905,520 1000,600 1190,800 1165,880 1420,940 1405,985 1345,1085 745,768 830,615'), ...slum, why: 'Vasserot' },
  { id: 'jouy-w', ring: J('1130,240 1220,275 1270,350 1335,470 1250,545 1150,610 1010,500 930,480 1050,330'), ...slum, why: 'Vasserot; the west tip of the block of rue de Jouy' },
  { id: 'fourcy-w', ring: J('910,160 1085,250 890,490 770,390 880,240'), ...slum, why: 'Vasserot' }, { id: 'grenier-e', ring: J('560,305 700,380 890,505 830,600 700,530 540,430'), ...slum, why: 'Vasserot' },
  { id: 'fauconnier-w', ring: J('1585,715 1640,745 1625,1000 1660,1090 1580,1070 1490,1195 1360,1130 1440,975'), ...slum, why: 'Vasserot' },
  { id: 'fauconnier-e', ring: J('1655,750 1900,800 1800,1080 1725,1190 1680,1100 1640,1010'), ...slum, why: 'Vasserot' },
  { id: 'ave-maria-s', ring: J('1335,1125 1540,1245 1680,1250 1615,1375 1315,1200'), ...slum, why: 'Vasserot' },
  // Marché du Temple: Mérindol's iron halls of 1863-65. Four blocks of them until 1901-05; only the easternmost still stands (Carreau du Temple)
  { id: 'temple-1', ring: M('425,372 550,187 650,262 525,445'), h: [8, 8], period: 3, kind: 'hall', year: 1865, roof: 'glass', why: 'pavilions pulled down 1901-05; outline is that of the later blocks' },
  { id: 'temple-2', ring: M('565,470 690,295 762,400 640,545'), h: [8, 8], period: 3, kind: 'hall', year: 1865, roof: 'glass', why: 'as temple-1' }, { id: 'temple-3', ring: M('692,580 825,400 915,470 780,645'), h: [8, 8], period: 3, kind: 'hall', year: 1865, roof: 'glass', why: 'as temple-1' },
  // Gare de Vincennes (1859, pulled down 1984-85), measured on the 1950 photograph
  { id: 'gare-front', ring: L('43.8,95.8 78.3,86.7 84.2,107.7 50.2,117'), h: [13, 13], period: 3, kind: 'solid', year: 1859, roof: 'zinc', why: '1950 photograph; height guessed from old views' },
  { id: 'gare-hall', ring: L('50.2,117 84.2,107.7 121,231 88,240'), h: [9, 9], period: 3, kind: 'hall', year: 1859, roof: 'glass', why: '1950 photograph; height guessed' }, { id: 'gare-wing', ring: L('80,92.5 91.5,89.3 109,149 96.6,152'), h: [7, 7], period: 3, kind: 'solid', year: 1859, roof: 'zinc', why: '1950 photograph; height guessed' },
  { id: 'gare-goods', ring: L('111,188 130,181 137,213 117,217'), h: [6, 6], period: 3, kind: 'solid', year: 1870, roof: 'zinc', why: '1950 photograph; date guessed' }, { id: 'charenton-w', ring: L('144,107 162.5,124 174,142 175,157 155,167 131,145 127,138'), h: [9, 15], period: 2, why: '1950 photograph' },
];
/** clear every building in here that is not of periods 1 to 3 (all = clear everything) before the blocks above go in */
export const CLEAR: { ring: Ring; all?: boolean; why: string }[] = [
  { ring: B('690,180 760,85 1290,320 1200,620 1060,860 960,1010 960,1130 1080,1260 930,1650 890,1800 600,1640 300,1480 380,1190 520,780'), why: 'Centre Pompidou and Quartier de l\'Horloge' },
  { ring: J('200,230 1130,120 1340,470 1230,560 1440,940 1500,820 1590,690 1910,790 1790,1160 1720,1200 1620,1385 1300,1210 690,850 440,690 100,390'), why: 'rebuilt block 16' },
  { ring: M('415,370 555,180 660,265 760,390 815,395 925,470 780,655 690,590 640,550'), all: true, why: 'flats of 1905-10 on the site of the Temple market' },
  { ring: L('58,32 104,34 200,150 145,262 100,262 40,140 40,85'), why: 'Opéra Bastille' }, { ring: L('-60,100 5,115 2,152 -62,136'), all: true, why: 'Métro station over the canal, 1900' }, { ring: L('-60,235 -30,235 -30,262 -60,262'), all: true, why: 'marina hut' },
];
/** buildings the database dates wrongly for us, by a point inside: [x, z, year, period, note] */
export const REDATE: [number, number, number, 1 | 2 | 3, string][] = [[-338, -1757, 1859, 3, 'Caserne du Prince Eugène'], [-303, -1700, 1859, 3, 'Caserne du Prince Eugène'], [-338, -1660, 1859, 3, 'Caserne du Prince Eugène'], [-385, -1712, 1859, 3, 'Caserne du Prince Eugène']];
/** 1896 names; keys as plainName() writes them. null: a later name with no 1896 one, left out. */
export const plainName = (n: string) => n.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/œ/g, 'oe').toLowerCase().replace(/[-'’\s]+/g, ' ').trim();
export const NAMES: Record<string, string | null> = {
  'boulevard de la bastille': 'Boulevard de la Contrescarpe', 'rue du pasteur wagner': 'Rue Daval', 'rue ferdinand duval': 'Rue des Juifs', 'rue madame de sevigne': 'Rue de Sévigné', 'rue rene boulanger': 'Rue de Bondy', 'rue yves toudic': 'Rue des Marais', 'rue lucien sampaix': 'Rue Albouy', 'rue leon jouhaux': 'Rue de l\'Entrepôt', 'rue jean pierre timbaud': 'Rue d\'Angoulême', 'rue roger verlomme': 'Rue de Béarn', 'impasse guemenee': 'Impasse Guéménée', 'rue du faubourg temple': 'Rue du Faubourg-du-Temple', 'pont de sully': 'Pont Sully',
};
/** modern squares, passages and streets named after 1896 */
export const LATER = /^(voie |sortie|acces|tunnel|souterrain|port |parvis|allee|esplanade|promenade|jardin|parking|passerelle|memorial|terrasse|villa|square (?!de la tour|du temple)|place (?!baudoyer|de l hotel|de la bastille|de la republique|des vosges|du chatelet|du marche|de thorigny|pasdeloup|mazas)|pont helene|passage (walter|amelot marais|de l ille|du gantelet|du jeu)|impasse emilienne|cour de l ile|rue (nicolas appert|clotilde|charles luizet|gaby|milo|toussaint|de l abbe migne|eugene spuller|gabriel vicaire|paul dubois|marcel gromaire|bernard de clairvaux|bassompierre|jules cousin|jacques henri|neuve saint pierre|de l hotel saint paul|pierre seel|edouard colonne|michel blanc|du grand veneur|de hesse|des oiseaux|lucien leuwen)|boulevard jules ferry)/;
export interface Way { name: string; line: P[]; w?: number }
/** streets that are gone. Names from the general nomenclature, places from Vasserot: the pairing of name and line in the Beaubourg block is a guess where marked ? */
export const OLD_STREETS: Way[] = [
  { name: 'Rue des Petits-Champs ?', line: B('606,533 800,602 1108,722'), w: 5 }, { name: 'Rue des Vieilles-Étuves ?', line: B('578,614 1044,822'), w: 4 }, { name: 'Rue de la Corroierie ?', line: B('440,1000 860,1166'), w: 5 }, { name: 'Rue de Venise ?', line: B('428,1078 825,1203'), w: 3 }, { name: 'Rue Maubuée', line: B('375,1213 550,1262 750,1322'), w: 6 }, { name: 'Rue Simon-le-Franc', line: B('750,1322 990,1430 1265,1580'), w: 6 }, { name: 'Rue du Poirier', line: B('720,1325 653,1515 623,1592'), w: 5 }, { name: 'Rue Pierre-au-Lard', line: B('653,1520 940,1648'), w: 4 }, { name: 'Rue Beaubourg', line: B('1280,315 1195,592 1045,820 965,960 915,1095 830,1200 755,1316'), w: 7 },
  { name: 'Rue de l\'Hôtel-de-Ville', line: J('450,612 735,780 1340,1112'), w: 6 }, { name: 'Rue Geoffroy-l\'Asnier', line: J('1110,232 900,500 720,770 690,850'), w: 7 },
  { name: 'Quai de Jemmapes', line: L('-85,-1735 -52,-1677 32,-1523'), w: 14 }, { name: 'Quai de Valmy', line: L('-133,-1716 -86,-1625 -32,-1500'), w: 14 },
];
/** open water in 1896 that is covered now, or measured by hand. y is the water level. */
export const OPEN_CANAL: Ring = L('-128,-1727 -102,-1733 -55,-1645 11,-1523 -13,-1509 -76,-1631'), CANAL_NORTH: Ring = L('-168,-1757 -146,-1768 -196,-1874 -262,-2004 -285,-1994 -218,-1862');
export const BASIN_NORTH: Ring = L('-73,128 -59,96 -18,108 -26,143');
/** vault openings in the gardens of Boulevard Richard-Lenoir seen in 1950 */
export const VAULT_HOLES: { p: P; r: number }[] = [{ p: [50.5, -164], r: 4 }];
export const BRIDGES: { name: string; a: P; b: P; w: number }[] = [
  { name: 'Pont au Change', a: [-1625, -443], b: [-1684, -328], w: 30 }, { name: 'Pont Notre-Dame', a: [-1489, -396], b: [-1547, -283], w: 20 }, { name: 'Pont d\'Arcole', a: [-1345, -312], b: [-1391, -221], w: 20 }, { name: 'Pont Louis-Philippe', a: [-1046, -112], b: [-1101, -30], w: 15 }, { name: 'Pont Marie', a: [-826, -10], b: [-869, 64], w: 23 }, { name: 'Pont Sully', a: [-591, 271], b: [-676, 306], w: 20 }, { name: 'Pont Sully (petit bras)', a: [-690, 307], b: [-885, 395], w: 20 },
  { name: 'Pont Saint-Louis', a: [-1238, 37], b: [-1166, 19], w: 12 }, { name: 'Pont de l\'Archevêché', a: [-1250, 82], b: [-1304, 193], w: 14 }, { name: 'Pont de la Tournelle', a: [-976, 222], b: [-1038, 313], w: 16 },
];
/** simple shapes on the skyline: [name, x, z, kind] placed by their coordinates (WGS84) */
export const SKYLINE: { name: string; lon: number; lat: number; kind: 'eiffel' | 'dome' | 'towers' | 'spire'; h: number; r: number; turn?: number }[] = [
  { name: 'Tour Eiffel', lon: 2.29448, lat: 48.85826, kind: 'eiffel', h: 300, r: 62 }, { name: 'Panthéon', lon: 2.34613, lat: 48.84622, kind: 'dome', h: 83, r: 16 }, { name: 'Notre-Dame', lon: 2.34945, lat: 48.85318, kind: 'towers', h: 69, r: 20, turn: .42 }, { name: 'Notre-Dame, flèche', lon: 2.35025, lat: 48.85295, kind: 'spire', h: 93, r: 4 }, { name: 'Saint-Jacques', lon: 2.34889, lat: 48.85800, kind: 'towers', h: 54, r: 6, turn: .4 }, { name: 'Sainte-Chapelle, flèche', lon: 2.34503, lat: 48.85541, kind: 'spire', h: 75, r: 3 }, { name: 'Colonne de Juillet', lon: 2.369139, lat: 48.853167, kind: 'spire', h: 0, r: 0 },
];
/** planted ground of 1896 inside the play area. line + w = strip */
export const GARDENS: { name: string; ring?: Ring; line?: P[]; w?: number }[] = [
  { name: 'Place des Vosges', ring: L('-323,-338 -222,-309 -202,-213 -228,-207 -342,-242') }, { name: 'Square du Temple', ring: M('300,470 370,420 560,540 730,650 735,680 640,860 590,870 500,790 300,600') },
  { name: 'Square de la Tour Saint-Jacques', ring: L('-1525,-558 -1455,-548 -1440,-497 -1465,-478 -1508,-490') }, { name: 'Square des Arts-et-Métiers', ring: L('-1168,-1535 -1130,-1523 -1158,-1445 -1195,-1458') },
  { name: 'Boulevard Richard-Lenoir', line: L('37,-112 72,-238'), w: 22 }, { name: 'Boulevard Richard-Lenoir', line: L('84,-275 113,-393'), w: 22 }, { name: 'Boulevard Richard-Lenoir', line: L('122,-425 170,-585 236,-775'), w: 22 }, { name: 'Boulevard Richard-Lenoir', line: L('250,-830 259,-880 256,-955'), w: 20 }, { name: 'Boulevard Richard-Lenoir', line: L('228,-1062 160,-1195'), w: 20 }, { name: 'Boulevard Richard-Lenoir', line: L('135,-1235 62,-1385'), w: 22 },
];
/** open ground of the square, whatever today's plot plan says */
export const SQUARE: Ring = L('-55,0 -45,-75 0,-118 45,-112 52,-70 92,-30 82,6 68,38 40,90 30,150 0,190 -5,150 -12,108 -60,90 -85,60');
/** the railed platform of the column */
export const COLUMN = { r: 15 };
/** labels for the map view: [name, lon, lat, height of the label] */
export const LANDMARKS: [string, number, number, number][] = [['Colonne de Juillet', 2.369139, 48.853167, 56], ['Gare de Vincennes', 2.37005, 48.8523, 26], ['Place des Vosges', 2.36553, 48.85560, 28], ['Hôtel de Sully', 2.36395, 48.85475, 30], ['Saint-Paul-Saint-Louis', 2.36135, 48.85460, 58], ['Temple du Marais', 2.36660, 48.85330, 38], ['Hôtel de Ville', 2.35245, 48.85645, 55], ['Saint-Gervais', 2.35470, 48.85550, 55], ['Tour Saint-Jacques', 2.34889, 48.85800, 64], ['Hôtel de Sens', 2.35880, 48.85345, 32], ['Bazar de l\'Hôtel de Ville', 2.35330, 48.85755, 34], ['Place de la République', 2.36380, 48.86745, 32], ['Marché du Temple', 2.36180, 48.86480, 22], ['Marché des Enfants-Rouges', 2.36240, 48.86290, 22], ['Arts et Métiers', 2.35530, 48.86680, 40], ['Hôtel de Soubise', 2.35920, 48.86030, 34], ['Musée Carnavalet', 2.36260, 48.85740, 32], ['Cirque d\'Hiver', 2.36760, 48.86330, 34], ['Saint-Merri', 2.35090, 48.85890, 42], ['Bassin de l\'Arsenal', 2.36700, 48.84990, 8], ['Canal Saint-Martin', 2.36845, 48.86770, 12], ['Notre-Dame', 2.34990, 48.85300, 105], ['Panthéon', 2.34613, 48.84622, 100], ['Tour Eiffel', 2.29448, 48.85826, 320], ['Place du Châtelet', 2.34725, 48.85745, 32]];
