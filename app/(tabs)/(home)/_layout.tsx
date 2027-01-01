import { Stack } from 'expo-router';

// Con un link diretto a una sezione, "indietro" porta comunque alla pagina iniziale
export const unstable_settings = { initialRouteName: 'index' };

export default function HomeLayout() {
  return (
    <Stack>
      <Stack.Screen name="index" options={{ headerShown: false, title: 'Home' }} />
      <Stack.Screen name="section/[id]" options={{ title: '' }} />
    </Stack>
  );
}
