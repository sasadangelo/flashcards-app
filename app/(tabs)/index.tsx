import { useFocusEffect } from '@react-navigation/native';
import { useRouter } from 'expo-router';
import { useCallback, useState } from 'react';
import { Button, ScrollView, StyleSheet, Text, View } from 'react-native';

import { SECTIONS, SectionId } from '../../constants/DeckData';
import { Deck } from '../../models/Deck';
import { ConfigManager } from '../../utils/ConfigManager';
import { ProgressTracker } from '../../utils/ProgressTracker';

import { StudySessionManager } from '../../models/StudySessionManager';
import { useStudySession } from '../contexts/StudySessionContext';

type DeckCounts = {
  newCount: number;
  reviewCount: number;
};

const sections = SECTIONS.map(({ id, title, decks }) => ({ id, title, decks: decks.map(data => new Deck(data, id)) }));
const decks = sections.flatMap(section => section.decks);
const groupName = decks[0].group;

export default function HomeScreen() {
  const router = useRouter();
  const { manager, setManager, setCurrentSession } = useStudySession();

  const [counts, setCounts] = useState<Record<string, DeckCounts>>({});

  const loadCounts = async () => {
    console.log('Loading counts...');
    const config = await ConfigManager.getConfig();
    console.log('Config:', config);

    // Carte che si possono ancora studiare oggi in una sezione
    const remainingFor = async (section: SectionId) => {
      const { dailyLimit, reviewLimit } = ConfigManager.getLimits(config, section);
      const newDone = await ProgressTracker.getNewCardsStudiedToday(section);
      const reviewDone = await ProgressTracker.getReviewCardsStudiedToday(section);
      console.log(`${section} studied today - New: ${newDone}, Review: ${reviewDone}`);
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

    setManager(newManager);

    const countsTemp: Record<string, DeckCounts> = {};

    for (const deck of decks) {
      const sessions = newManager.getSessions().filter(s => s.deck.name === deck.name);
      const newCount = sessions
        .filter(s => s.mode === 'new')
        .reduce((acc, s) => acc + s.cardsToStudy.length, 0);

      const reviewCount = sessions
        .filter(s => s.mode === 'review')
        .reduce((acc, s) => acc + s.cardsToStudy.length, 0);

      countsTemp[deck.name] = { newCount, reviewCount };

      console.log(`Deck ${deck.name} - New: ${newCount}, Review: ${reviewCount}`);
    }

    setCounts(countsTemp);
  };

  useFocusEffect(
    useCallback(() => {
      loadCounts();
    }, [])
  );

  const handleStartSession = (deckName: string, mode: 'new' | 'review') => {
    if (!manager) {
      console.warn('No manager available');
      return;
    }

    const session = manager.getSessions().find(
      s => s.deck.name === deckName && s.mode === mode
    );

    if (session) {
      console.log(`Starting session for deck ${deckName}, mode ${mode}`);
      setCurrentSession(session);
      router.push('/study');
    } else {
      console.warn(`No session found for deck ${deckName} mode ${mode}`);
    }
  };

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Text style={styles.groupTitle}>{groupName}</Text>

      {sections.map((section) => (
        <View key={section.id} style={styles.section}>
          <Text style={styles.sectionTitle}>{section.title}</Text>

          {section.decks.map((deck) => (
            <View key={deck.name} style={styles.deckRow}>
              <Text style={styles.deckName}>{deck.name}</Text>

              <View style={styles.buttonsRow}>
                <Button
                  title={`🆕 ${counts[deck.name]?.newCount ?? 0}`}
                  onPress={() => handleStartSession(deck.name, 'new')}
                  disabled={!counts[deck.name] || counts[deck.name].newCount === 0}
                  color="#3498db"
                />
                <Button
                  title={`🔁 ${counts[deck.name]?.reviewCount ?? 0}`}
                  onPress={() => handleStartSession(deck.name, 'review')}
                  disabled={!counts[deck.name] || counts[deck.name].reviewCount === 0}
                  color="#2ecc71"
                />
              </View>
            </View>
          ))}
        </View>
      ))}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flexGrow: 1, justifyContent: 'center', alignItems: 'center', padding: 20 },
  groupTitle: {
    fontSize: 24,
    marginBottom: 20,
    fontWeight: 'bold',
  },
  section: { width: '100%', marginBottom: 16 },
  sectionTitle: {
    fontSize: 22,
    fontWeight: 'bold',
    marginBottom: 12,
    paddingLeft: 20,
  },
  deckRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  deckName: {
    fontSize: 20,
    flex: 1,
    paddingLeft: 20,
    marginRight: 20,
  },
  buttonsRow: {
    flexDirection: 'row',
    gap: 10,
  },
});
