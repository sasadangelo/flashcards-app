import AsyncStorage from '@react-native-async-storage/async-storage';
import log from '../utils/logger';

// Una delle due parole di un Minimal Pair: immagine e audio sono quelli della carta di vocabolario
export interface PairWord {
    word: string;
    deck: string; // slug del deck di vocabolario
    name: string; // nome della carta in quel deck
}

// Dati base letti da JSON, senza deckSlug
export interface CardData {
    name: string;
    back: string;
    front_note?: string;
    abbreviation?: string;
    synonyms?: string[];
    back_note?: string;
    region?: string;
    nationality?: string;
    languages?: string[];
    plural?: string | string[]; // più forme se sono tutte corrette: dwarves, dwarfs
    ipa: string;
    categories: string[];
    // Irregular verb fields
    simple_past?: string;
    past_participle?: string;
    // Minimal Pair: le due parole mostrate e l'indice di quella da riconoscere
    pair?: PairWord[];
    answer?: number;
}

const logger = log.extend('Card');

export class Card {
    name: string;
    back: string;
    front_note?: string;
    abbreviation?: string;
    synonyms?: string[];
    back_note?: string;
    region?: string;
    nationality?: string;
    languages?: string[];
    plural?: string | string[]; // più forme se sono tutte corrette: dwarves, dwarfs
    ipa: string;
    categories: string[];
    // Irregular verb fields
    simple_past?: string;
    past_participle?: string;
    pair?: PairWord[];
    answer?: number;

    constructor({ name, back, front_note, abbreviation, synonyms, back_note, region, nationality, languages, plural, ipa, categories, simple_past, past_participle, pair, answer }: CardData) {
        this.name = name;
        this.back = back;
        this.front_note = front_note;
        this.abbreviation = abbreviation;
        this.synonyms = synonyms || [];
        this.back_note = back_note;
        this.region = region;
        this.nationality = nationality;
        this.languages = languages || [];
        this.plural = plural;
        this.ipa = ipa;
        this.categories = categories;
        this.simple_past = simple_past;
        this.past_participle = past_participle;
        this.pair = pair;
        this.answer = answer;
    }

    async getNextReviewDate(): Promise<Date | null> {
        try {
            const key = `card_${this.name}_nextReview`;
            const dateStr = await AsyncStorage.getItem(key);
            const result = dateStr ? new Date(dateStr) : null;
            logger.debug(`${this.name} -> ${result}`);
            return result;
        } catch (error) {
            console.error(`Error for card ${this.name}:`, error);
            return null;
        }
    }

    async getReviewData(): Promise<{
        reps: number;
        interval: number;
        easeFactor: number;
        nextReview: Date | null;
    }> {
        try {
            const [repsStr, intervalStr, easeStr, nextStr] = await Promise.all([
                AsyncStorage.getItem(`card_${this.name}_reps`),
                AsyncStorage.getItem(`card_${this.name}_interval`),
                AsyncStorage.getItem(`card_${this.name}_ease`),
                AsyncStorage.getItem(`card_${this.name}_nextReview`)
            ]);

            const reviewData = {
                reps: repsStr ? parseInt(repsStr, 10) : 0,
                interval: intervalStr ? parseInt(intervalStr, 10) : 0,
                easeFactor: easeStr ? parseFloat(easeStr) : 2.5,
                nextReview: nextStr ? new Date(nextStr) : null,
            };

            logger.debug(`${this.name} ${JSON.stringify(reviewData)}`);
            return reviewData;
        } catch (error) {
            logger.error(`Error for card ${this.name}: ${error}`);
            return {
                reps: 0,
                interval: 0,
                easeFactor: 2.5,
                nextReview: null,
            };
        }
    }
}
