import { useRouter } from 'expo-router';
import { ScrollView, StyleSheet, Text } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { SectionCard } from '../../../components/SectionCard';
import { SECTIONS } from '../../../constants/DeckData';
import { useRefreshSessionsOnFocus, useStudySession } from '../../contexts/StudySessionContext';

export default function HomeScreen() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const { manager } = useStudySession();
  useRefreshSessionsOnFocus();

  return (
    <ScrollView contentContainerStyle={[styles.container, { paddingTop: insets.top + 20 }]}>
      <Text style={styles.title}>WordBuddy</Text>
      <Text style={styles.subtitle}>Cosa vuoi allenare oggi?</Text>

      {SECTIONS.map((section) => (
        <SectionCard
          key={section.id}
          section={section}
          counts={manager?.countCards(session => session.deck.section === section.id)}
          onPress={() => router.push({ pathname: '/section/[id]', params: { id: section.id } })}
        />
      ))}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    width: '100%',
    maxWidth: 560,
    alignSelf: 'center',
    paddingHorizontal: 20,
    paddingBottom: 20,
    gap: 16,
  },
  title: { fontSize: 32, fontWeight: 'bold' },
  subtitle: { fontSize: 17, color: '#555', marginTop: -12 },
});
