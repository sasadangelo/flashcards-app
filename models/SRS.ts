import AsyncStorage from '@react-native-async-storage/async-storage';
import { Clock } from '../utils/Clock';
import log from '../utils/logger';
import { Card } from './Card';

type Difficulty = 'again' | 'hard' | 'good' | 'easy';

const difficultyMap: Record<Difficulty, number> = {
    again: 0,
    hard: 3,
    good: 4,
    easy: 5,
};

const logger = log.extend('SRS');

// Restituisce newInterval con variazione random in base al difficulty
function applyRandomness(interval: number, difficulty: Difficulty): number {
    let randomness = 0;

    switch (difficulty) {
        case 'again':
            randomness = 0;   // nessuna variazione
            break;
        case 'hard':
            randomness = 0.05; // ±5%
            break;
        case 'good':
            randomness = 0.10; // ±10%
            break;
        case 'easy':
            randomness = 0.15; // ±15%
            break;
    }

    const variation = (Math.random() * 2 - 1) * randomness; // tra -randomness e +randomness
    return Math.max(1, Math.round(interval * (1 + variation)));
}

// Data (a mezzanotte) tra `interval` giorni, nel formato salvato in AsyncStorage
function nextReviewDateString(interval: number): string {
    const nextDate = Clock.today();
    nextDate.setDate(nextDate.getDate() + interval);
    const year = nextDate.getFullYear();
    const month = (nextDate.getMonth() + 1).toString().padStart(2, '0');
    const day = nextDate.getDate().toString().padStart(2, '0');
    return `${year}-${month}-${day}T00:00:00`;
}

// Carta saltata: non torna mai, né come nuova né come ripasso
const SKIPPED_REVIEW_DATE = '9999-12-31T00:00:00';
// Carta "Conosco": primo ripasso tra 45 e 90 giorni
const KNOWN_MIN_DAYS = 45;
const KNOWN_MAX_DAYS = 90;
const CARD_FIELDS = ['reps', 'interval', 'ease', 'nextReview', 'difficulty', 'status'];

export class SRS {
    // Ottieni la base della chiave per una card
    getKeyBase(card: Card): string {
        return `card_${card.name}`;
    }

    // Metodo principale per gestire la risposta (aggiorna reps, ease, interval, nextReview)
    async handleAnswer(card: Card, difficulty: Difficulty) {
        const now = new Date();
        const keyBase = this.getKeyBase(card);

        // Leggi dati correnti dalla card tramite il metodo dedicato
        const { reps, interval, easeFactor } = await card.getReviewData();

        const quality = difficultyMap[difficulty];

        let newReps = reps;
        let newEase = easeFactor;
        let newInterval = interval;

        if (quality < 3) {
            // Se la qualità è bassa, resetta il conteggio ripetizioni e imposta intervallo a 1
            newReps = 0;
            newInterval = 1;
        } else {
            newReps += 1;
            // Calcola nuovo ease factor basato sulla formula SM-2
            newEase = Math.max(
                1.3,
                easeFactor + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
            );

            if (newReps === 1) {
                newInterval = 1;
            } else if (newReps === 2) {
                newInterval = 6;
            } else {
                newInterval = Math.round(interval * newEase);
            }
            // Applica la randomness in base al difficulty
            newInterval = applyRandomness(newInterval, difficulty);
        }

        // Calcola la data del prossimo review
        const today = Clock.today();
        const nextDateStr = nextReviewDateString(newInterval);

        logger.debug('[SRS:handleAnswer] SRS today: ', today)
        logger.debug('[SRS:handleAnswer] SRS new interval: ', newInterval)
        logger.debug('[SRS:handleAnswer] SRS next date: ', nextDateStr)

        // Salva tutti i dati in AsyncStorage in modo atomico
        await AsyncStorage.multiSet([
            [`${keyBase}_reps`, newReps.toString()],
            [`${keyBase}_interval`, newInterval.toString()],
            [`${keyBase}_ease`, newEase.toFixed(4)],
            [`${keyBase}_nextReview`, nextDateStr],
            [`${keyBase}_difficulty`, difficulty],
        ]);

        logger.debug(
            `[SRS:handleAnswer] ${card.name} → reps: ${newReps}, ease: ${newEase}, next: ${nextDateStr}`
        );
    }

    // "Salta": la carta è conosciuta benissimo e non va più ripetuta
    async skip(card: Card) {
        const keyBase = this.getKeyBase(card);
        await AsyncStorage.multiSet([
            [`${keyBase}_nextReview`, SKIPPED_REVIEW_DATE],
            [`${keyBase}_status`, 'skipped'],
        ]);
        logger.debug(`[SRS:skip] ${card.name} skipped`);
    }

    // "Conosco": la carta va direttamente in memoria a lungo termine
    async markKnown(card: Card) {
        const keyBase = this.getKeyBase(card);
        const interval = KNOWN_MIN_DAYS + Math.floor(Math.random() * (KNOWN_MAX_DAYS - KNOWN_MIN_DAYS + 1));
        const nextDateStr = nextReviewDateString(interval);
        await AsyncStorage.multiSet([
            [`${keyBase}_reps`, '3'],
            [`${keyBase}_interval`, interval.toString()],
            [`${keyBase}_ease`, '2.5000'],
            [`${keyBase}_nextReview`, nextDateStr],
            [`${keyBase}_difficulty`, 'easy'],
            [`${keyBase}_status`, 'known'],
        ]);
        logger.debug(`[SRS:markKnown] ${card.name} → interval: ${interval}, next: ${nextDateStr}`);
    }

    // Nomi delle carte saltate, in ordine alfabetico
    static async getSkippedCardNames(): Promise<string[]> {
        const keys = (await AsyncStorage.getAllKeys()).filter(
            key => key.startsWith('card_') && key.endsWith('_status')
        );
        const entries = await AsyncStorage.multiGet(keys);
        return entries
            .filter(([, value]) => value === 'skipped')
            .map(([key]) => key.slice('card_'.length, -'_status'.length))
            .sort();
    }

    // Nomi delle carte già viste almeno una volta, comprese quelle saltate
    static async getSeenCardNames(): Promise<Set<string>> {
        const keys = await AsyncStorage.getAllKeys();
        return new Set(
            keys
                .filter(key => key.startsWith('card_') && key.endsWith('_nextReview'))
                .map(key => key.slice('card_'.length, -'_nextReview'.length))
        );
    }

    // Rimette in studio una carta saltata: torna a essere una carta nuova
    static async restoreCard(name: string) {
        await AsyncStorage.multiRemove(CARD_FIELDS.map(field => `card_${name}_${field}`));
        logger.debug(`[SRS:restoreCard] ${name} restored as new`);
    }
}
