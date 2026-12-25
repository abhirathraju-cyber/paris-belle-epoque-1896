/** All prices, in centimes: 1 franc = 20 sous = 100 centimes. src B = Baedeker, Paris and Environs, 12th edition 1896, pp. 17-18, taken at the low end for the Bastille; A = written on a wine shop's front in Atget's pictures of the Rue des Rosiers, about 1910; I = inferred. See "Rooms" in docs/SOURCES.md. */
export type Price = { fr: string; en: string; c: number; src: 'B' | 'A' | 'I' };
export const CAFE = {
  coffee: { fr: 'un café', en: 'Coffee, black, in a glass', c: 30, src: 'B' },
  milk: { fr: 'un café au lait', en: 'Coffee with milk', c: 40, src: 'I' },
  red: { fr: 'un verre de rouge', en: 'Red wine', c: 20, src: 'I' },
  white: { fr: 'un verre de blanc', en: 'White wine', c: 25, src: 'I' },
  beer: { fr: 'un bock', en: 'Beer', c: 30, src: 'B' },
  absinthe: { fr: 'une absinthe', en: 'Absinthe, with water and sugar', c: 40, src: 'B' },
  lemonade: { fr: 'une limonade', en: 'Lemonade', c: 30, src: 'I' },
  croissant: { fr: 'un croissant', en: 'Croissant', c: 10, src: 'I' },
  tartine: { fr: 'une tartine beurrée', en: 'Buttered bread', c: 15, src: 'I' },
  egg: { fr: 'un œuf dur', en: 'Hard-boiled egg', c: 10, src: 'I' },
} satisfies Record<string, Price>;
export type CafeItem = keyof typeof CAFE;
/** what one leaves the waiter: Baedeker's 10 centimes */ export const TIP = 10;
export const BAKERY = {
  long: { fr: 'un pain long', en: 'Long loaf', c: 40, src: 'I' }, round: { fr: 'une miche', en: 'Round loaf', c: 45, src: 'I' }, roll: { fr: 'un petit pain', en: 'Roll', c: 5, src: 'I' },
  croissant: { fr: 'un croissant', en: 'Croissant', c: 5, src: 'I' }, brioche: { fr: 'une brioche', en: 'Brioche', c: 10, src: 'I' },
} satisfies Record<string, Price>;
export const TOBACCO = {
  cigarettes: { fr: 'un paquet de cigarettes', en: 'Twenty cigarettes', c: 50, src: 'B' }, matches: { fr: 'une boîte d’allumettes', en: 'Box of matches', c: 10, src: 'I' },
  stamp: { fr: 'un timbre à trois sous', en: 'Stamp for a letter', c: 15, src: 'B' }, paper: { fr: 'le journal', en: 'Newspaper', c: 5, src: 'I' },
} satisfies Record<string, Price>;
/** standing at the zinc of a back street: half of what a café asks, paid as it is poured (M3) */
export const WINEBAR = {
  red: { fr: 'un verre de rouge', en: 'Red wine', c: 10, src: 'A' }, white: { fr: 'un verre de blanc', en: 'White wine', c: 15, src: 'I' }, beer: { fr: 'un bock', en: 'Beer', c: 30, src: 'A' }, lemonade: { fr: 'une limonade', en: 'Lemonade', c: 15, src: 'I' },
} satisfies Record<string, Price>;
/** the barber of a poor street (M3): no price of 1896 found */
export const BARBER = {
  shave: { fr: 'la barbe', en: 'A shave', c: 20, src: 'I' }, cut: { fr: 'les cheveux', en: 'A haircut', c: 40, src: 'I' },
} satisfies Record<string, Price>;
/** the second-hand dealer in the arch of no. 23 (M3): what she asks, and the least she takes (rooms/haggle.ts). No price list found */
export const DEALER = {
  clock: { fr: 'le réveil', en: 'The alarm clock', c: 180, least: 110, src: 'I' }, mill: { fr: 'le moulin à café', en: 'The coffee mill', c: 120, least: 75, src: 'I' }, pan: { fr: 'la casserole en cuivre', en: 'The copper pan', c: 150, least: 95, src: 'I' },
  candle: { fr: 'le bougeoir', en: 'The candlestick', c: 60, least: 25, src: 'I' }, uncle: { fr: 'le portrait', en: 'The portrait', c: 90, least: 30, src: 'I' }, oil: { fr: 'la burette', en: 'The oil can', c: 30, least: 20, src: 'I' },
} satisfies Record<string, Price & { least: number }>;
/** the covered market of the Blancs-Manteaux (M3), small amounts to eat walking. Inferred */
export const MARKET = {
  cherries: { fr: 'un cornet de cerises', en: 'A cone of cherries', c: 20, src: 'I' }, radishes: { fr: 'une botte de radis', en: 'A bunch of radishes', c: 10, src: 'I' }, cheese: { fr: 'un petit fromage', en: 'A small cheese', c: 25, src: 'I' },
} satisfies Record<string, Price>;
/** the bicycle workshop of the Rue Saint-Antoine (behind PLAY). No price list of such a shop found: kept within reach of the player's purse */
export const CYCLES = {
  wheel: { fr: 'redresser la roue', en: 'Straighten the front wheel', c: 60, src: 'I' }, lamp: { fr: 'une lanterne à réflecteur', en: 'A bigger lamp with a reflector', c: 350, src: 'I' }, saddle: { fr: 'une selle de course', en: 'A racing saddle', c: 300, src: 'I' }, paint: { fr: 'repeindre le cadre', en: 'Paint the frame', c: 200, src: 'I' },
} satisfies Record<string, Price>;
/** hats and ready-made suits of the hatter and tailor (behind PLAY): the order of the prices is right for the time, the figures are ours, kept within reach of the player's purse */
export const DRESS = {
  straw: { fr: 'un canotier', en: 'Straw boater', c: 245, src: 'I' }, bowler: { fr: 'un melon', en: 'Bowler', c: 450, src: 'I' }, top: { fr: 'un haut-de-forme', en: 'Top hat', c: 900, src: 'I' }, grey: { fr: 'un complet gris', en: 'Grey flannel suit', c: 1200, src: 'I' }, navy: { fr: 'un complet de serge', en: 'Navy serge suit', c: 1400, src: 'I' }, velvet: { fr: 'un complet de velours', en: 'Corduroy suit', c: 1250, src: 'I' }, black: { fr: 'veston noir, pantalon gris', en: 'Black coat, grey trousers', c: 1800, src: 'I' },
} satisfies Record<string, Price>;
/** dairy and grocery (behind PLAY) */
export const DAIRY = {
  milk: { fr: 'un bol de lait', en: 'A bowl of milk', c: 10, src: 'I' }, brie: { fr: 'une part de brie', en: 'A piece of Brie', c: 25, src: 'I' }, chocolate: { fr: 'une barre de chocolat', en: 'A bar of chocolate', c: 20, src: 'I' }, sardines: { fr: 'une boîte de sardines', en: 'A tin of sardines', c: 60, src: 'I' },
} satisfies Record<string, Price>;
/** old views of the quarter at the print shop (behind PLAY) */
export const PRINTS = {
  colonne: { fr: 'eau-forte', en: 'Etching', c: 150, src: 'I' }, boulevard: { fr: 'eau-forte', en: 'Etching', c: 150, src: 'I' }, lamoignon: { fr: 'eau-forte', en: 'Etching', c: 200, src: 'I' }, tourelle: { fr: 'dessin', en: 'Drawing', c: 250, src: 'I' }, baudin: { fr: 'dessin', en: 'Drawing', c: 250, src: 'I' }, gare: { fr: 'dessin', en: 'Drawing', c: 120, src: 'I' }, vue: { fr: 'vue de Paris', en: 'View of Paris', c: 300, src: 'I' }, fete: { fr: 'souvenir', en: 'Souvenir', c: 50, src: 'I' },
} satisfies Record<string, Price>;
/** wine and coal at 16 Rue des Rosiers (M3) */
export const BOUGNAT = {
  red: { fr: 'un verre de rouge', en: 'A glass of red', c: 10, src: 'A' }, white: { fr: 'un petit blanc', en: 'A small white', c: 15, src: 'I' }, cantal: { fr: 'du pain et du cantal', en: 'Bread and Cantal', c: 20, src: 'I' }, wood: { fr: 'un margotin', en: 'A bundle of kindling', c: 10, src: 'I' },
} satisfies Record<string, Price>;
/** the pharmacy beside the print shop, Rue Saint-Antoine; all inferred */
export const PHARMACY = {
  jujube: { fr: 'de la pâte de jujube', en: 'Jujube paste, for the throat', c: 25, src: 'I' }, wine: { fr: 'un verre de vin de quinquina', en: 'A glass of cinchona wine', c: 30, src: 'I' }, arnica: { fr: 'un flacon d’arnica', en: 'A bottle of arnica, for knees', c: 75, src: 'I' }, weigh: { fr: 'se peser', en: 'Weigh yourself', c: 10, src: 'I' },
} satisfies Record<string, Price>;
/** the Grand Café, 68 Rue de Rivoli (M3), at the upper end of what Baedeker gives; as: which glass (rooms/kit.ts) */
export const GRANDCAFE = {
  coffee: { fr: 'une demi-tasse', en: 'A small black coffee', c: 50, src: 'B', as: 'coffee' }, milk: { fr: 'un café au lait', en: 'Coffee with milk', c: 75, src: 'I', as: 'milk' }, beer: { fr: 'un bock', en: 'Beer', c: 40, src: 'B', as: 'beer' }, white: { fr: 'un verre de sauternes', en: 'A glass of Sauternes', c: 75, src: 'I', as: 'white' }, absinthe: { fr: 'une absinthe', en: 'Absinthe', c: 60, src: 'B', as: 'absinthe' }, lemonade: { fr: 'une citronnade', en: 'Lemonade', c: 60, src: 'I', as: 'lemonade' },
} satisfies Record<string, Price & { as: string }>;
/** the eating house in the Rue Vieille-du-Temple (M3); all inferred. board: as chalked on the slate */
export const CREMERIE = {
  coffee: { fr: 'un bol de café au lait', en: 'A bowl of coffee with milk', c: 15, src: 'I', board: 'Café au lait' }, soup: { fr: 'une soupe', en: 'Soup', c: 20, src: 'I', board: 'Soupe' }, eggs: { fr: 'deux œufs sur le plat', en: 'Two fried eggs', c: 30, src: 'I', board: 'Œufs sur le plat' }, rice: { fr: 'du riz au lait', en: 'Rice pudding', c: 20, src: 'I', board: 'Riz au lait' },
} satisfies Record<string, Price & { board: string }>;
