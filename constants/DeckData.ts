import type { DeckData } from '../models/Deck';

import deckData1 from '../app/data/decks/most-frequent-100/deck.json';
import deckData2 from '../app/data/decks/next-100-essential/deck.json';
import deckData3 from '../app/data/decks/third-100-essential/deck.json';
import deckData4 from '../app/data/decks/fourth-350-essential/deck.json';
import deckData5 from '../app/data/decks/fifth-350-essential/deck.json';
import deckData6 from '../app/data/decks/sixth-500-essential/deck.json';
import deckData7 from '../app/data/decks/seventh-500-essential/deck.json';
import deckData8 from '../app/data/decks/eighth-500-essential/deck.json';
import deckData9 from '../app/data/decks/ninth-500-essential/deck.json';

import minimalPairs1 from '../app/data/minimal-pairs/minimal-pairs-short-long-vowels/deck.json';
import minimalPairs2 from '../app/data/minimal-pairs/minimal-pairs-diphthongs/deck.json';
import minimalPairs3 from '../app/data/minimal-pairs/minimal-pairs-consonants/deck.json';

export type SectionId = 'vocabulary' | 'minimal-pairs';

export interface Section {
    id: SectionId;
    title: string;
    color: string;
    decks: DeckData[];
}

// Sections of the home page, in order, with their decks from easiest to hardest
export const SECTIONS: Section[] = [
    {
        id: 'vocabulary',
        title: 'Vocabulary',
        color: '#2f6fde',
        decks: [deckData1, deckData2, deckData3, deckData4, deckData5, deckData6, deckData7, deckData8, deckData9],
    },
    {
        id: 'minimal-pairs',
        title: 'Minimal Pair',
        color: '#e8663d',
        decks: [minimalPairs1, minimalPairs2, minimalPairs3],
    },
];
