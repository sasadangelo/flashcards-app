// app/contexts/DeckContext.tsx
import React, { createContext, useContext, useEffect, useState } from 'react';
import { Deck } from '../../models/Deck';
import { migrateRenamedCards } from '../../utils/CardMigrations';

import deckData5 from '../data/decks/fifth-350-essential/deck.json';
import deckData6 from '../data/decks/sixth-500-essential/deck.json';
import deckData7 from '../data/decks/seventh-500-essential/deck.json';
import deckData8 from '../data/decks/eighth-500-essential/deck.json';
import deckData9 from '../data/decks/ninth-500-essential/deck.json';
import deckData4 from '../data/decks/fourth-350-essential/deck.json';
import deckData1 from '../data/decks/most-frequent-100/deck.json';
import deckData2 from '../data/decks/next-100-essential/deck.json';
import deckData3 from '../data/decks/third-100-essential/deck.json';

const DeckContext = createContext<Deck[] | undefined>(undefined);

export const DeckProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    const [decks, setDecks] = useState<Deck[]>([]);

    useEffect(() => {
        const load = async () => {
            // Move SRS progress of renamed cards before any card reads it
            await migrateRenamedCards();
            const loadedDecks = [
                new Deck(deckData1),
                new Deck(deckData2),
                new Deck(deckData3),
                new Deck(deckData4),
                new Deck(deckData5),
                new Deck(deckData6),
                new Deck(deckData7),
                new Deck(deckData8),
                new Deck(deckData9),
            ];
            setDecks(loadedDecks);
            console.log('Decks loaded:', loadedDecks.map(d => d.name));
        };
        load();
    }, []);

    return <DeckContext.Provider value={decks}>{children}</DeckContext.Provider>;
};

export const useDecks = () => {
    const context = useContext(DeckContext);
    if (!context) throw new Error('useDecks must be used within DeckProvider');
    return context;
};
