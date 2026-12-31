import { Picker } from '@react-native-picker/picker';
import { useFocusEffect } from '@react-navigation/native';
import React, { useCallback, useEffect, useState } from 'react';
import { Alert, Button, ScrollView, StyleSheet, Switch, Text, TextInput, View } from 'react-native';
import { SRS } from '../../models/SRS';
import { AppConfig, CardOrder, ConfigManager } from '../../utils/ConfigManager';

// "minimal_pair:eat/it:eat" -> "eat / it (eat)"
const cardLabel = (name: string) => {
    const pair = name.match(/^minimal_pair:(.+)\/(.+):(.+)$/);
    return pair ? `${pair[1]} / ${pair[2]} (${pair[3]})` : name.replace(/_/g, ' ');
};

export default function SettingsScreen() {
    const [config, setConfig] = useState<AppConfig>({
        dailyLimit: 20,
        reviewLimit: 50,
        minimalPairsDailyLimit: 10,
        minimalPairsReviewLimit: 10,
        autoAudio: true,
        cardOrder: 'sequential',
    });

    const [loading, setLoading] = useState(true);
    const [skippedCards, setSkippedCards] = useState<string[]>([]);
    const [showSkipped, setShowSkipped] = useState(false);

    const loadSkippedCards = useCallback(async () => {
        setSkippedCards(await SRS.getSkippedCardNames());
    }, []);

    // Ricarica la lista ogni volta che si apre la pagina (le carte si saltano dallo studio)
    useFocusEffect(
        useCallback(() => {
            loadSkippedCards();
        }, [loadSkippedCards])
    );

    const restoreCard = async (name: string) => {
        await SRS.restoreCard(name);
        await loadSkippedCards();
    };

    useEffect(() => {
        (async () => {
            const loadedConfig = await ConfigManager.getConfig();
            setConfig(loadedConfig);
            setLoading(false);
        })();
    }, []);

    const saveConfig = async (partial: Partial<AppConfig>) => {
        const newConfig = { ...config, ...partial };
        setConfig(newConfig);
        await ConfigManager.updateConfig(partial);
    };

    const resetConfig = async () => {
        await ConfigManager.resetConfig();
        const defaultConfig = await ConfigManager.getConfig();
        setConfig(defaultConfig);
        Alert.alert('Configurazione resettata ai valori di default');
    };

    const resetProgress = async () => {
        try {
            await ConfigManager.resetProgress();
            await loadSkippedCards();
            Alert.alert('Progressi resettati');
        } catch (e) {
            Alert.alert('Errore nel resettare i progressi');
            console.error('Errore nel resetProgress:', e);
        }
    };

    if (loading) {
        return (
            <View style={styles.container}>
                <Text>Caricamento configurazione...</Text>
            </View>
        );
    }

    return (
        <ScrollView style={styles.scroll} contentContainerStyle={styles.container}>
            <Text style={styles.label}>Vocabulary: limite carte nuove al giorno</Text>
            <TextInput
                style={styles.input}
                keyboardType="number-pad"
                value={config.dailyLimit.toString()}
                onChangeText={text => {
                    const val = parseInt(text) || 0;
                    saveConfig({ dailyLimit: val });
                }}
            />

            <Text style={styles.label}>Vocabulary: limite carte da ripassare al giorno</Text>
            <TextInput
                style={styles.input}
                keyboardType="number-pad"
                value={config.reviewLimit.toString()}
                onChangeText={text => {
                    const val = parseInt(text) || 0;
                    saveConfig({ reviewLimit: val });
                }}
            />

            <Text style={styles.label}>Minimal Pair: limite carte nuove al giorno</Text>
            <TextInput
                style={styles.input}
                keyboardType="number-pad"
                value={config.minimalPairsDailyLimit.toString()}
                onChangeText={text => {
                    const val = parseInt(text) || 0;
                    saveConfig({ minimalPairsDailyLimit: val });
                }}
            />

            <Text style={styles.label}>Minimal Pair: limite carte da ripassare al giorno</Text>
            <TextInput
                style={styles.input}
                keyboardType="number-pad"
                value={config.minimalPairsReviewLimit.toString()}
                onChangeText={text => {
                    const val = parseInt(text) || 0;
                    saveConfig({ minimalPairsReviewLimit: val });
                }}
            />

            <View style={styles.switchRow}>
                <Text style={styles.label}>Audio automatico</Text>
                <Switch
                    value={config.autoAudio}
                    onValueChange={value => saveConfig({ autoAudio: value })}
                />
            </View>

            <Text style={styles.label}>Ordine carte</Text>
            <Picker
                selectedValue={config.cardOrder}
                onValueChange={value => saveConfig({ cardOrder: value as CardOrder })}
                style={styles.picker}
            >
                <Picker.Item label="Sequenziale" value="sequential" />
                <Picker.Item label="Casuale" value="random" />
            </Picker>

            <View style={styles.buttons}>
                <Button title="Reset Configurazione" onPress={resetConfig} color="#e67e22" />
            </View>

            <View style={styles.buttons}>
                <Button
                    title={`${showSkipped ? 'Nascondi' : 'Mostra'} carte saltate (${skippedCards.length})`}
                    onPress={() => setShowSkipped(!showSkipped)}
                    color="#7f8c8d"
                />
            </View>

            {showSkipped && skippedCards.length === 0 && (
                <Text style={styles.emptyText}>Nessuna carta saltata</Text>
            )}
            {showSkipped && skippedCards.map(name => (
                <View key={name} style={styles.skippedRow}>
                    <Text style={styles.skippedName}>{cardLabel(name)}</Text>
                    <Button title="Ripristina" onPress={() => restoreCard(name)} color="#27ae60" />
                </View>
            ))}

            <View style={styles.buttons}>
                <Button title="Reset Progressi" onPress={resetProgress} color="#c0392b" />
            </View>
        </ScrollView>
    );
}

const styles = StyleSheet.create({
    scroll: { flex: 1 },
    container: { padding: 20, justifyContent: 'flex-start' },
    label: { fontSize: 16, marginVertical: 8 },
    input: {
        borderWidth: 1,
        borderColor: '#ccc',
        borderRadius: 5,
        paddingHorizontal: 10,
        height: 40,
    },
    switchRow: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginVertical: 12,
    },
    picker: {
        height: 50,
        width: '100%',
    },
    buttons: {
        marginTop: 20,
    },
    skippedRow: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
        paddingVertical: 6,
        borderBottomWidth: 1,
        borderBottomColor: '#eee',
    },
    skippedName: { fontSize: 16 },
    emptyText: { marginTop: 10, color: '#777', textAlign: 'center' },
});
