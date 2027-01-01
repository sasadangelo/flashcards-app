import { useFocusEffect } from '@react-navigation/native';
import { Redirect, Stack, useLocalSearchParams, useRouter } from 'expo-router';
import { useCallback, useState } from 'react';
import { ScrollView, StyleSheet } from 'react-native';

import { DeckCard } from '../../../../components/DeckCard';
import { SECTIONS } from '../../../../constants/DeckData';
import { SRS } from '../../../../models/SRS';
import { useRefreshSessionsOnFocus, useStudySession } from '../../../contexts/StudySessionContext';

export default function SectionScreen() {
  const router = useRouter();
  const { id } = useLocalSearchParams<{ id: string }>();
  const { manager, setCurrentSession } = useStudySession();
  const [seenCards, setSeenCards] = useState<Set<string> | null>(null);
  useRefreshSessionsOnFocus();

  useFocusEffect(
    useCallback(() => {
      SRS.getSeenCardNames().then(setSeenCards);
    }, [])
  );

  const section = SECTIONS.find(s => s.id === id);
  if (!section) return <Redirect href="/" />;

  const startSession = (slug: string, mode: 'new' | 'review') => {
    const session = manager?.getSessions().find(s => s.deck.slug === slug && s.mode === mode);
    if (!session) return;
    setCurrentSession(session);
    router.push('/study');
  };

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Stack.Screen
        options={{
          title: section.title,
          headerStyle: { backgroundColor: section.color },
          headerTintColor: '#fff',
          headerTitleStyle: { fontSize: 22, fontWeight: 'bold' },
        }}
      />

      {section.decks.map((deck) => (
        <DeckCard
          key={deck.slug}
          deck={deck}
          color={section.color}
          counts={manager?.countCards(s => s.deck.slug === deck.slug) ?? { newCount: 0, reviewCount: 0 }}
          seen={seenCards ? deck.cards.filter(card => seenCards.has(card.name)).length : undefined}
          onStart={(mode) => startSession(deck.slug, mode)}
        />
      ))}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { width: '100%', maxWidth: 560, alignSelf: 'center', padding: 16, gap: 14 },
});
