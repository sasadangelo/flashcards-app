import { audiosMap as fifth350Audio } from '@/app/data/decks/fifth-350-essential/audiosMap';
import { audiosMap as fourth350Audio } from '@/app/data/decks/fourth-350-essential/audiosMap';
import { audiosMap as mf100Audio } from '@/app/data/decks/most-frequent-100/audiosMap';
import { audiosMap as next100Audio } from '@/app/data/decks/next-100-essential/audiosMap';
import { audiosMap as sixth500Audio } from '@/app/data/decks/sixth-500-essential/audiosMap';
import { audiosMap as seventh500Audio } from '@/app/data/decks/seventh-500-essential/audiosMap';
import { audiosMap as eighth500Audio } from '@/app/data/decks/eighth-500-essential/audiosMap';
import { audiosMap as ninth500Audio } from '@/app/data/decks/ninth-500-essential/audiosMap';
import { audiosMap as third100Audio } from '@/app/data/decks/third-100-essential/audiosMap';

import { imagesMap as fifth350Image } from '@/app/data/decks/fifth-350-essential/imagesMap';
import { imagesMap as fourth350Image } from '@/app/data/decks/fourth-350-essential/imagesMap';
import { imagesMap as mf100Image } from '@/app/data/decks/most-frequent-100/imagesMap';
import { imagesMap as next100Image } from '@/app/data/decks/next-100-essential/imagesMap';
import { imagesMap as sixth500Image } from '@/app/data/decks/sixth-500-essential/imagesMap';
import { imagesMap as seventh500Image } from '@/app/data/decks/seventh-500-essential/imagesMap';
import { imagesMap as eighth500Image } from '@/app/data/decks/eighth-500-essential/imagesMap';
import { imagesMap as ninth500Image } from '@/app/data/decks/ninth-500-essential/imagesMap';
import { imagesMap as third100Image } from '@/app/data/decks/third-100-essential/imagesMap';

// Immagini e audio di ogni deck di vocabolario, per slug
export const audiosMaps: Record<string, any> = {
    'most-frequent-100': mf100Audio,
    'next-100-essential': next100Audio,
    'third-100-essential': third100Audio,
    'fourth-350-essential': fourth350Audio,
    'fifth-350-essential': fifth350Audio,
    'sixth-500-essential': sixth500Audio,
    'seventh-500-essential': seventh500Audio,
    'eighth-500-essential': eighth500Audio,
    'ninth-500-essential': ninth500Audio,
};

export const imagesMaps: Record<string, any> = {
    'most-frequent-100': mf100Image,
    'next-100-essential': next100Image,
    'third-100-essential': third100Image,
    'fourth-350-essential': fourth350Image,
    'fifth-350-essential': fifth350Image,
    'sixth-500-essential': sixth500Image,
    'seventh-500-essential': seventh500Image,
    'eighth-500-essential': eighth500Image,
    'ninth-500-essential': ninth500Image,
};
