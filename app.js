import { useEffect, useState } from 'react';
import { Linking, Platform, Pressable, ScrollView, StatusBar, StyleSheet, Text, View } from 'react-native';
import * as Notifications from 'expo-notifications';

const WEBETU = 'https://progres.mesrs.dz/webetu/';
const DAYS = ['الأحد', 'الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];

Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowBanner: true,
    shouldShowList: true,
    shouldPlaySound: true,
    shouldSetBadge: false,
  }),
});

const pad = (n) => String(n).padStart(2, '0');

// midnight of today + n days
const day = (n = 0) => {
  const d = new Date();
  d.setHours(0, 0, 0, 0);
  d.setDate(d.getDate() + n);
  return d.getTime();
};

const at = (from, i, hour, minute) => {
  const d = new Date(from);
  d.setDate(d.getDate() + i);
  d.setHours(hour, minute, 0, 0);
  return d;
};

const name = (d) => `${DAYS[d.getDay()]} ${pad(d.getDate())}/${pad(d.getMonth() + 1)}`;

async function schedule(hour, minute, from) {
  await Notifications.cancelAllScheduledNotificationsAsync();
  for (let i = 0; i < 30; i++) {
    const date = at(from, i, hour, minute);
    if (date.getTime() <= Date.now()) continue;
    await Notifications.scheduleNotificationAsync({
      content: {
        title: 'احجز وجبتك 🍽️',
        body: 'الحجز في WebEtu يحبس على 00:00',
        sound: true,
        data: { hour, minute, from },
      },
      trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date, channelId: 'meal' },
    });
  }
}

export default function App() {
  const [hour, setHour] = useState(20);
  const [minute, setMinute] = useState(0);
  const [from, setFrom] = useState(null); // first day that needs a reminder
  const [message, setMessage] = useState('');

  useEffect(() => {
    (async () => {
      const [n] = await Notifications.getAllScheduledNotificationsAsync();
      const d = n?.content?.data;
      if (d?.from === undefined) return;
      const start = Math.max(d.from, day());
      setHour(d.hour);
      setMinute(d.minute);
      setFrom(start);
      await schedule(d.hour, d.minute, start);
    })();
  }, []);

  const activate = async (start) => {
    try {
      if (Platform.OS === 'android') {
        await Notifications.setNotificationChannelAsync('meal', {
          name: 'تذكير الوجبة',
          importance: Notifications.AndroidImportance.HIGH,
        });
      }
      const { granted } = await Notifications.requestPermissionsAsync();
      if (!granted) return setMessage('فعّل الإشعارات من Settings');
      await schedule(hour, minute, start);
      setFrom(start);
      setMessage('');
    } catch (e) {
      setMessage('صرا خطأ: ' + e.message);
    }
  };

  const disable = async () => {
    await Notifications.cancelAllScheduledNotificationsAsync();
    setFrom(null);
    setMessage('');
  };

  const change = (setter, step, max) => () => {
    setter((v) => (v + step + max) % max);
    setMessage('ورك «فعّل» باش يتحفظ الوقت');
  };

  let status = '🔕 التذكير مازال ما تفعلش';
  if (from !== null) {
    let next = at(from, 0, hour, minute);
    if (next.getTime() <= Date.now()) next = at(from, 1, hour, minute);
    status = `🔔 التذكير الجاي: ${name(next)} على ${pad(hour)}:${pad(minute)}`;
    if (from > day()) status = `✅ راك حاجز حتى ${name(new Date(from))}\n${status}`;
  }

  const greeting = new Date().getHours() < 12 ? 'صباح الخير' : 'مساء الخير';

  const stepper = (value, setter, step, max) => (
    <View style={styles.column}>
      <Pressable style={styles.arrow} onPress={change(setter, step, max)}><Text style={styles.arrowText}>▲</Text></Pressable>
      <Text style={styles.time}>{pad(value)}</Text>
      <Pressable style={styles.arrow} onPress={change(setter, -step, max)}><Text style={styles.arrowText}>▼</Text></Pressable>
    </View>
  );

  const button = (label, onPress, color, extra) => (
    <Pressable
      style={({ pressed }) => [styles.button, { backgroundColor: color, opacity: pressed ? 0.7 : 1 }, extra]}
      onPress={onPress}
    >
      <Text style={styles.buttonText}>{label}</Text>
    </Pressable>
  );

  return (
    <ScrollView style={styles.page} contentContainerStyle={styles.content} bounces={false}>
      <StatusBar barStyle="light-content" />
      <View style={styles.hero}>
        <View style={styles.badge}><Text style={styles.badgeIcon}>🎓</Text></View>
        <Text style={styles.greeting}>{greeting} 👋</Text>
        <Text style={styles.welcome}>مرحبا بيك يا طالب</Text>
        <Text style={styles.sub}>ركز فقرايتك، والوجبة أنا نفكرك بيها 🍽️</Text>
      </View>

      <View style={[styles.card, styles.lift]}>
        <Text style={styles.status}>{message || status}</Text>
      </View>

      <View style={styles.card}>
        <Text style={styles.heading}>وقتاش نفكرك؟</Text>
        <View style={styles.clock}>
          {stepper(hour, setHour, 1, 24)}
          <Text style={styles.time}>:</Text>
          {stepper(minute, setMinute, 5, 60)}
        </View>
        {button('فعّل التذكير من اليوم', () => activate(day()), '#0f766e')}
      </View>

      <View style={styles.card}>
        <Text style={styles.heading}>حجزت؟ قولي شحال من يوم</Text>
        <View style={styles.row}>
          {button('يوم', () => activate(day(1)), '#b45309', styles.third)}
          {button('يومين', () => activate(day(2)), '#b45309', styles.third)}
          {button('3 أيام', () => activate(day(3)), '#b45309', styles.third)}
        </View>
      </View>

      <View style={styles.footer}>
        {button('افتح WebEtu', () => Linking.openURL('shortcuts://run-shortcut?name=WebEtu').catch(() => Linking.openURL(WEBETU)), '#14213d')}
        <Pressable onPress={disable}><Text style={styles.stop}>وقف التذكير</Text></Pressable>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  page: { flex: 1, backgroundColor: '#eef2f7' },
  content: { paddingBottom: 40 },
  hero: {
    backgroundColor: '#14213d', alignItems: 'center', paddingTop: 70, paddingBottom: 52,
    paddingHorizontal: 20, borderBottomLeftRadius: 36, borderBottomRightRadius: 36,
  },
  badge: { width: 78, height: 78, borderRadius: 39, backgroundColor: '#f4a924', alignItems: 'center', justifyContent: 'center', marginBottom: 12 },
  badgeIcon: { fontSize: 40 },
  greeting: { color: '#f4a924', fontSize: 18, textAlign: 'center' },
  welcome: { color: '#fff', fontSize: 30, fontWeight: '800', textAlign: 'center', marginVertical: 4 },
  sub: { color: '#c7d0e3', fontSize: 15, textAlign: 'center' },
  card: { backgroundColor: '#fff', borderRadius: 18, padding: 16, marginHorizontal: 18, marginTop: 14 },
  lift: { marginTop: -28, elevation: 4, shadowColor: '#14213d', shadowOpacity: 0.15, shadowRadius: 10, shadowOffset: { width: 0, height: 4 } },
  status: { textAlign: 'center', color: '#14213d', fontSize: 16, lineHeight: 28 },
  heading: { fontSize: 18, fontWeight: '700', color: '#14213d', textAlign: 'center' },
  clock: { flexDirection: 'row', direction: 'ltr', justifyContent: 'center', alignItems: 'center', marginVertical: 4 },
  column: { alignItems: 'center', marginHorizontal: 12 },
  arrow: { padding: 8 },
  arrowText: { fontSize: 22, color: '#0f766e' },
  time: { fontSize: 46, fontWeight: '700', color: '#14213d' },
  row: { flexDirection: 'row', gap: 8 },
  third: { flex: 1 },
  button: { borderRadius: 12, padding: 14, marginTop: 10 },
  buttonText: { color: '#fff', fontSize: 17, fontWeight: '700', textAlign: 'center' },
  footer: { marginHorizontal: 18, marginTop: 6 },
  stop: { textAlign: 'center', color: '#64748b', padding: 14 },
});
