// app/contexts/StudySessionContext.tsx
import { useFocusEffect } from '@react-navigation/native';
import React, { createContext, useCallback, useContext, useRef, useState } from 'react';
import type { SectionId } from '../../constants/DeckData';
import { StudySession } from '../../models/StudySession';
import { StudySessionManager } from '../../models/StudySessionManager';
import { ConfigManager } from '../../utils/ConfigManager';
import { ProgressTracker } from '../../utils/ProgressTracker';
import { useDecks } from './DeckContext';

interface StudySessionContextType {
    manager: StudySessionManager | null;
    refreshSessions: () => Promise<void>;
    currentSession: StudySession | null;
    setCurrentSession: (session: StudySession | null) => void;
}

const StudySessionContext = createContext<StudySessionContextType | undefined>(undefined);

export const StudySessionProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    const decks = useDecks(); // Prendiamo i deck già caricati dal DeckContext
    const [manager, setManager] = useState<StudySessionManager | null>(null);
    const [currentSession, setCurrentSession] = useState<StudySession | null>(null);
    const lastRefresh = useRef(0);

    // Ricalcola le carte che si possono ancora studiare oggi
    const refreshSessions = useCallback(async () => {
        if (decks.length === 0) return;
        const refresh = ++lastRefresh.current;
        const config = await ConfigManager.getConfig();

        const remainingFor = async (section: SectionId) => {
            const { dailyLimit, reviewLimit } = ConfigManager.getLimits(config, section);
            const newDone = await ProgressTracker.getNewCardsStudiedToday(section);
            const reviewDone = await ProgressTracker.getReviewCardsStudiedToday(section);
            return {
                dailyLimit: Math.max(0, dailyLimit - newDone),
                reviewLimit: Math.max(0, reviewLimit - reviewDone),
            };
        };

        const newManager = new StudySessionManager(decks, {
            vocabulary: await remainingFor('vocabulary'),
            'minimal-pairs': await remainingFor('minimal-pairs'),
        });
        await newManager.loadAllSessions();

        // Se nel frattempo è partito un altro aggiornamento, vale quello più recente
        if (refresh === lastRefresh.current) setManager(newManager);
    }, [decks]);

    return (
        <StudySessionContext.Provider value={{ manager, refreshSessions, currentSession, setCurrentSession }}>
            {children}
        </StudySessionContext.Provider>
    );
};

export function useStudySession() {
    const context = useContext(StudySessionContext);
    if (!context) {
        throw new Error('useStudySession must be used within a StudySessionProvider');
    }
    return context;
}

// Aggiorna i conteggi ogni volta che la schermata torna visibile
export function useRefreshSessionsOnFocus() {
    const { refreshSessions } = useStudySession();
    useFocusEffect(
        useCallback(() => {
            refreshSessions();
        }, [refreshSessions])
    );
}
