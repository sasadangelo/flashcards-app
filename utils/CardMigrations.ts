import AsyncStorage from '@react-native-async-storage/async-storage';
import log from './logger';

const logger = log.extend('CardMigrations');

// Card renamed after a release: old name -> new name.
// SRS progress is stored by card name, so without this the progress of a renamed card is lost.
const RENAMED_CARDS: Record<string, string> = {
    gabbage: 'cabbage',
    shiny: 'shine',
    bacteria: 'bacterium',
    lice: 'louse',
    dice: 'die_noun',
};

const SRS_FIELDS = ['reps', 'interval', 'ease', 'nextReview', 'difficulty', 'status'];

const keysFor = (name: string) => SRS_FIELDS.map((field) => `card_${name}_${field}`);

export async function migrateRenamedCards(): Promise<void> {
    for (const [oldName, newName] of Object.entries(RENAMED_CARDS)) {
        try {
            const oldKeys = keysFor(oldName);
            const oldValues = await AsyncStorage.multiGet(oldKeys);
            if (oldValues.every(([, value]) => value === null)) continue;

            const newValues = await AsyncStorage.multiGet(keysFor(newName));
            if (newValues.every(([, value]) => value === null)) {
                const pairs: [string, string][] = [];
                oldValues.forEach(([, value], i) => {
                    if (value !== null) pairs.push([`card_${newName}_${SRS_FIELDS[i]}`, value]);
                });
                await AsyncStorage.multiSet(pairs);
                logger.info(`Migrated progress ${oldName} -> ${newName}`);
            }
            await AsyncStorage.multiRemove(oldKeys);
        } catch (error) {
            logger.error(`Migration ${oldName} -> ${newName} failed: ${error}`);
        }
    }
}
