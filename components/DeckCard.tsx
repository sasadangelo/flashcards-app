import { Ionicons } from '@expo/vector-icons';
import { Image, Pressable, StyleSheet, Text, View } from 'react-native';

import { imagesMaps } from '../constants/DeckAssets';
import type { DeckData } from '../models/Deck';
import type { CardCounts } from '../models/StudySessionManager';

type Mode = 'new' | 'review';

type Props = {
  deck: DeckData;
  color: string;
  counts: CardCounts;
  seen?: number; // carte già viste; undefined finché non sono caricate
  onStart: (mode: Mode) => void;
};

// Copertina di ogni deck: una carta di vocabolario, o due per i Minimal Pair
const COVERS: Record<string, { deck: string; name: string }[]> = {
  'most-frequent-100': [{ deck: 'most-frequent-100', name: 'cat' }],
  'next-100-essential': [{ deck: 'next-100-essential', name: 'house' }],
  'third-100-essential': [{ deck: 'third-100-essential', name: 'butterfly' }],
  'fourth-350-essential': [{ deck: 'fourth-350-essential', name: 'kangaroo' }],
  'fifth-350-essential': [{ deck: 'fifth-350-essential', name: 'panda' }],
  'sixth-500-essential': [{ deck: 'sixth-500-essential', name: 'penguin' }],
  'seventh-500-essential': [{ deck: 'seventh-500-essential', name: 'toucan' }],
  'eighth-500-essential': [{ deck: 'eighth-500-essential', name: 'dragon_fruit' }],
  'ninth-500-essential': [{ deck: 'ninth-500-essential', name: 'doughnut' }],
  'minimal-pairs-short-long-vowels': [
    { deck: 'most-frequent-100', name: 'sheep' },
    { deck: 'next-100-essential', name: 'ship' },
  ],
  'minimal-pairs-diphthongs': [
    { deck: 'fourth-350-essential', name: 'beer' },
    { deck: 'most-frequent-100', name: 'bear' },
  ],
  'minimal-pairs-consonants': [
    { deck: 'next-100-essential', name: 'mouth' },
    { deck: 'most-frequent-100', name: 'mouse' },
  ],
};

function StartButton({ icon, label, count, color, onPress }: {
  icon: 'sparkles' | 'repeat';
  label: string;
  count: number;
  color: string;
  onPress: () => void;
}) {
  const disabled = count === 0;
  const tint = disabled ? '#767676' : '#fff';
  return (
    <Pressable
      onPress={onPress}
      disabled={disabled}
      accessibilityRole="button"
      accessibilityLabel={`${label}: ${count}`}
      style={({ pressed }) => [
        styles.button,
        { backgroundColor: disabled ? '#eef0f3' : color },
        pressed && styles.pressed,
      ]}
    >
      <Ionicons name={icon} size={18} color={tint} />
      <Text style={[styles.buttonText, { color: tint }]}>{label}</Text>
      <Text style={[styles.buttonText, { color: tint }]}>{count}</Text>
    </Pressable>
  );
}

// Card di un deck: copertina, avanzamento e pulsanti per studiare le carte di oggi
export function DeckCard({ deck, color, counts, seen, onStart }: Props) {
  const total = deck.cards.length;
  const covers = COVERS[deck.slug] ?? [];

  return (
    <View style={styles.card}>
      <View style={styles.header}>
        <View style={[styles.cover, { backgroundColor: `${color}22` }]}>
          {covers.map(({ deck: slug, name }, index) => (
            <View
              key={name}
              style={[
                covers.length === 1 ? styles.single : styles.double,
                covers.length > 1 && (index === 0 ? styles.doubleFirst : styles.doubleSecond),
              ]}
            >
              <Image source={imagesMaps[slug]?.[name]} style={styles.image} resizeMode="contain" />
            </View>
          ))}
        </View>

        <View style={styles.info}>
          <Text style={styles.name}>{deck.name}</Text>
          <View style={styles.track}>
            <View style={[styles.fill, { backgroundColor: color, width: `${((seen ?? 0) / total) * 100}%` }]} />
          </View>
          <Text style={styles.progress}>{seen ?? '…'} di {total} carte viste</Text>
        </View>
      </View>

      <View style={styles.buttons}>
        <StartButton icon="sparkles" label="Nuove" count={counts.newCount} color={color} onPress={() => onStart('new')} />
        <StartButton icon="repeat" label="Ripasso" count={counts.reviewCount} color="#1e8449" onPress={() => onStart('review')} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: { backgroundColor: '#fff', borderRadius: 22, padding: 14, gap: 14, elevation: 3 },
  header: { flexDirection: 'row', alignItems: 'center', gap: 14 },

  cover: { width: 92, height: 92, borderRadius: 18, alignItems: 'center', justifyContent: 'center' },
  single: { width: 74, height: 74, borderRadius: 14, padding: 6, backgroundColor: '#fff' },
  double: {
    position: 'absolute',
    width: 52,
    height: 52,
    borderRadius: 12,
    padding: 5,
    backgroundColor: '#fff',
    elevation: 2,
  },
  doubleFirst: { top: 8, left: 7, transform: [{ rotate: '-6deg' }] },
  doubleSecond: { bottom: 8, right: 7, transform: [{ rotate: '6deg' }] },
  image: { width: '100%', height: '100%' },

  info: { flex: 1 },
  name: { fontSize: 18, fontWeight: 'bold', color: '#1b1f24' },
  track: { height: 8, borderRadius: 4, backgroundColor: '#e6e8ec', marginTop: 10, overflow: 'hidden' },
  fill: { height: '100%', borderRadius: 4 },
  progress: { fontSize: 13, color: '#5f6670', marginTop: 5 },

  buttons: { flexDirection: 'row', gap: 10 },
  button: {
    flex: 1,
    minHeight: 46,
    borderRadius: 14,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 7,
  },
  buttonText: { fontSize: 16, fontWeight: 'bold' },
  pressed: { opacity: 0.8 },
});
