// app/contexts/DeckContext.tsx
import React, { createContext, useContext, useEffect, useState } from 'react';
import { SECTIONS } from '../../constants/DeckData';
import { Deck } from '../../models/Deck';
import { migrateRenamedCards } from '../../utils/CardMigrations';


const DeckContext = createContext<Deck[] | undefined>(undefined);

export const DeckProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    const [decks, setDecks] = useState<Deck[]>([]);

    useEffect(() => {
        const load = async () => {
            // Move SRS progress of renamed cards before any card reads it
            await migrateRenamedCards();
            const loadedDecks = SECTIONS.flatMap(section => section.decks.map(data => new Deck(data, section.id)));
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
