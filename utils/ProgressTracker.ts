import AsyncStorage from '@react-native-async-storage/async-storage';
import type { SectionId } from '../constants/DeckData';
import { Clock } from './Clock';
import log from './logger';

const NEW_CARDS_COUNT_KEY = 'newCardsStudiedCount';
const NEW_CARDS_DATE_KEY = 'newCardsStudiedDate';

const REVIEW_CARDS_COUNT_KEY = 'reviewCardsStudiedCount';
const REVIEW_CARDS_DATE_KEY = 'reviewCardsStudiedDate';

// Ogni sezione ha i suoi contatori. Il vocabolario usa le chiavi senza prefisso, già salvate sui telefoni
const keyFor = (key: string, section: SectionId) => (section === 'vocabulary' ? key : `${section}_${key}`);

const logger = log.extend('ProgressTracker');

export class ProgressTracker {
    static async _getTodayDateString() {
        const today = await Clock.today();
        const year = today.getFullYear();
        const month = String(today.getMonth() + 1).padStart(2, '0');
        const day = String(today.getDate()).padStart(2, '0');
        const todayStr = `${year}-${month}-${day}`;
        log.info(`Today is ${todayStr}`);
        return todayStr; // "YYYY-MM-DD"
    }

    // --- Nuove carte ---

    static async getNewCardsStudiedToday(section: SectionId): Promise<number> {
        const todayStr = await this._getTodayDateString();
        const storedDate = await AsyncStorage.getItem(keyFor(NEW_CARDS_DATE_KEY, section));
        log.debug(`Stored NEW date: ${storedDate}`);

        if (storedDate !== todayStr) {
            log.info(`New day detected. Resetting NEW count.`);
            await AsyncStorage.setItem(keyFor(NEW_CARDS_DATE_KEY, section), todayStr);
            await AsyncStorage.setItem(keyFor(NEW_CARDS_COUNT_KEY, section), '0');
            return 0;
        }

        const countStr = await AsyncStorage.getItem(keyFor(NEW_CARDS_COUNT_KEY, section));
        log.debug(`Loaded NEW count: ${countStr}`);
        return countStr ? parseInt(countStr, 10) : 0;
    }

    static async incrementNewCardsStudied(section: SectionId): Promise<void> {
        const count = await this.getNewCardsStudiedToday(section);
        const newCount = count + 1;
        await AsyncStorage.setItem(keyFor(NEW_CARDS_COUNT_KEY, section), newCount.toString());
        log.info(`Incremented NEW cards to ${newCount}`);
    }

    // --- Carte da ripasso ---

    static async getReviewCardsStudiedToday(section: SectionId): Promise<number> {
        const todayStr = await this._getTodayDateString();
        const storedDate = await AsyncStorage.getItem(keyFor(REVIEW_CARDS_DATE_KEY, section));
        log.debug(`Stored REVIEW date: ${storedDate}`);

        if (storedDate !== todayStr) {
            log.info(`New day detected. Resetting REVIEW count.`);
            await AsyncStorage.setItem(keyFor(REVIEW_CARDS_DATE_KEY, section), todayStr);
            await AsyncStorage.setItem(keyFor(REVIEW_CARDS_COUNT_KEY, section), '0');
            return 0;
        }

        const countStr = await AsyncStorage.getItem(keyFor(REVIEW_CARDS_COUNT_KEY, section));
        log.debug(`Loaded REVIEW count: ${countStr}`);
        return countStr ? parseInt(countStr, 10) : 0;
    }

    static async incrementReviewCardsStudied(section: SectionId): Promise<void> {
        const count = await this.getReviewCardsStudiedToday(section);
        const newCount = count + 1;
        await AsyncStorage.setItem(keyFor(REVIEW_CARDS_COUNT_KEY, section), newCount.toString());
        log.info(`Incremented REVIEW cards to ${newCount}`);
    }

    // --- Reset totale progressi (usare solo se serve resettare manualmente) ---

    static async resetAllProgress(): Promise<void> {
        const keys = [NEW_CARDS_COUNT_KEY, NEW_CARDS_DATE_KEY, REVIEW_CARDS_COUNT_KEY, REVIEW_CARDS_DATE_KEY];
        const sections: SectionId[] = ['vocabulary', 'minimal-pairs'];
        await AsyncStorage.multiRemove(sections.flatMap(section => keys.map(key => keyFor(key, section))));
        log.info(`All progress reset complete.`);
    }
}
