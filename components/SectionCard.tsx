import { Ionicons } from '@expo/vector-icons';
import { Image, ImageSourcePropType, Pressable, StyleSheet, Text, View } from 'react-native';

import { imagesMaps } from '../constants/DeckAssets';
import type { Section, SectionId } from '../constants/DeckData';
import type { CardCounts } from '../models/StudySessionManager';

const firstDeckImages = imagesMaps['most-frequent-100'];
const secondDeckImages = imagesMaps['next-100-essential'];

type Props = {
  section: Section;
  counts?: CardCounts; // undefined finché le carte di oggi non sono caricate
  onPress: () => void;
};

const DESCRIPTIONS: Record<SectionId, string> = {
  vocabulary: 'Guarda l’immagine, ricorda la parola',
  'minimal-pairs': 'Ascolta e riconosci la parola giusta',
};

function Picture({ source, style }: { source: ImageSourcePropType; style?: object }) {
  return (
    <View style={[styles.picture, style]}>
      <Image source={source} style={styles.pictureImage} resizeMode="contain" />
    </View>
  );
}

function Artwork({ section: { id, color } }: { section: Section }) {
  if (id === 'vocabulary') {
    return (
      <View style={styles.artwork}>
        <Picture source={secondDeckImages.house} style={styles.fanLeft} />
        <Picture source={firstDeckImages.apple} style={styles.fanRight} />
        <Picture source={firstDeckImages.cat} style={styles.fanCenter} />
      </View>
    );
  }
  return (
    <View style={styles.artwork}>
      <Picture source={firstDeckImages.sheep} style={styles.pairLeft} />
      <View style={styles.speaker}>
        <Ionicons name="volume-high" size={26} color={color} />
      </View>
      <Picture source={secondDeckImages.ship} style={styles.pairRight} />
    </View>
  );
}

// Grande card della pagina iniziale che apre una sezione
export function SectionCard({ section, counts, onPress }: Props) {
  const description = DESCRIPTIONS[section.id];
  const done = counts && counts.newCount + counts.reviewCount === 0;

  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={`${section.title}. ${description}`}
      style={({ pressed }) => [styles.card, { backgroundColor: section.color }, pressed && styles.pressed]}
    >
      <View style={[styles.bubble, styles.bubbleTop]} />
      <View style={[styles.bubble, styles.bubbleBottom]} />

      <Artwork section={section} />

      <View style={styles.footer}>
        <View style={styles.texts}>
          <Text style={styles.title}>{section.title}</Text>
          <Text style={styles.description}>{description}</Text>
          <View style={styles.pills}>
            {done && <Text style={styles.pill}>✅ Fatto per oggi</Text>}
            {!done && <Text style={styles.pill}>🆕 {counts?.newCount ?? '…'}</Text>}
            {!done && <Text style={styles.pill}>🔁 {counts?.reviewCount ?? '…'}</Text>}
          </View>
        </View>
        <Ionicons name="chevron-forward-circle" size={40} color="#fff" />
      </View>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  card: {
    flex: 1,
    minHeight: 260,
    borderRadius: 28,
    padding: 20,
    overflow: 'hidden',
    elevation: 5,
  },
  pressed: { opacity: 0.9, transform: [{ scale: 0.98 }] },

  bubble: { position: 'absolute', borderRadius: 999, backgroundColor: 'rgba(255,255,255,0.12)' },
  bubbleTop: { width: 220, height: 220, top: -80, right: -50 },
  bubbleBottom: { width: 160, height: 160, bottom: -60, left: -40 },

  artwork: { flex: 1, minHeight: 130, flexDirection: 'row', alignItems: 'center', justifyContent: 'center' },
  picture: {
    width: 104,
    height: 104,
    borderRadius: 18,
    padding: 10,
    backgroundColor: '#fff',
    elevation: 4,
  },
  pictureImage: { width: '100%', height: '100%' },
  fanLeft: { transform: [{ rotate: '-12deg' }], marginRight: -18 },
  fanCenter: { position: 'absolute', elevation: 6, transform: [{ translateY: -8 }] },
  fanRight: { transform: [{ rotate: '12deg' }], marginLeft: 70 },
  pairLeft: { transform: [{ rotate: '-6deg' }] },
  pairRight: { transform: [{ rotate: '6deg' }] },
  speaker: {
    width: 48,
    height: 48,
    borderRadius: 24,
    marginHorizontal: -8,
    zIndex: 1,
    elevation: 8,
    backgroundColor: '#fff',
    alignItems: 'center',
    justifyContent: 'center',
  },

  footer: { flexDirection: 'row', alignItems: 'flex-end', gap: 12 },
  texts: { flex: 1 },
  title: { fontSize: 28, fontWeight: 'bold', color: '#fff' },
  description: { fontSize: 15, color: '#fff', marginTop: 2 },
  pills: { flexDirection: 'row', gap: 8, marginTop: 10 },
  pill: {
    fontSize: 15,
    fontWeight: '600',
    color: '#222',
    backgroundColor: '#fff',
    borderRadius: 14,
    paddingHorizontal: 12,
    paddingVertical: 4,
    overflow: 'hidden',
  },
});
