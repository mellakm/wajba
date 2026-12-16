#!/usr/bin/env python3
"""Applies the iPhone / Arabic-French / multi-account changes to fuih/webetu-apk v1.3.0.
Usage: python3 patch.py <path-to-app-folder>
Every edit asserts that the expected text exists exactly once, so a mismatch stops the build."""
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'app'


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf8') as f:
        return f.read()


def wr(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf8') as f:
        f.write(s)


def sub(s, old, new, n=1):
    c = s.count(old)
    assert c == n, 'expected %d match(es), found %d for: %r' % (n, c, old[:70])
    return s.replace(old, new)


def dq(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('$', '\\$') + '"'


# ---------------------------------------------------------------- dictionary
DICT = [
    # login
    ("Réservation automatique des repas ONOU", "الحجز التلقائي لوجبات ONOU"),
    ("Identifiants WebEtu / PROGRES", "بيانات الدخول إلى WebEtu / PROGRES"),
    ("Matricule BAC (Nom d'utilisateur)", "رقم تسجيل البكالوريا (اسم المستخدم)"),
    ("Ex: 2024xxxxxxxx", "مثال: 2024xxxxxxxx"),
    ("Veuillez saisir votre matricule", "الرجاء إدخال رقم التسجيل"),
    ("Mot de passe PROGRES", "كلمة سر PROGRES"),
    ("Veuillez saisir votre mot de passe", "الرجاء إدخال كلمة السر"),
    ("Se souvenir de moi", "تذكرني"),
    ("Double authentification (2FA)", "التحقق بخطوتين (2FA)"),
    ("Ouvrez votre application d'authentification (Google Authenticator, Authy...) et saisissez le code à 6 chiffres.",
     "افتح تطبيق المصادقة (Google Authenticator، Authy...) وأدخل الرمز المكوّن من 6 أرقام."),
    ("Code de sécurité (6 chiffres)", "رمز الأمان (6 أرقام)"),
    ("Validation du code...", "جارٍ التحقق من الرمز..."),
    ("Connexion en cours...", "جارٍ تسجيل الدخول..."),
    ("Valider le code 2FA", "تأكيد رمز 2FA"),
    ("Se connecter", "تسجيل الدخول"),
    ("Retour à la saisie des identifiants", "الرجوع لإدخال بيانات الدخول"),
    ("Connexion sécurisée via l'API officielle PROGRES & ONOU", "اتصال آمن عبر الواجهة الرسمية لـ PROGRES و ONOU"),
    ("Veuillez saisir le code à 6 chiffres de votre application Authenticator.",
     "الرجاء إدخال الرمز المكوّن من 6 أرقام من تطبيق المصادقة."),
    ("Retour", "رجوع"),
    # api messages
    ("Code de vérification 2FA (MFA) requis.", "رمز التحقق بخطوتين (2FA) مطلوب."),
    ("Code 2FA incorrect ou expiré. Veuillez vérifier sur votre application Authenticator.",
     "رمز 2FA خاطئ أو منتهي الصلاحية. تحقق من تطبيق المصادقة."),
    ("Matricule ou mot de passe incorrect (Invalid credentials).", "رقم التسجيل أو كلمة السر غير صحيحة."),
    ("Session non authentifiée.", "الجلسة غير مصادق عليها."),
    ("Déjà réservé", "محجوز مسبقاً"),
    ("Déjà réservé sur le serveur", "محجوز مسبقاً على الخادم"),
    ("Réservé avec succès!", "تم الحجز بنجاح!"),
    # engine summaries (static ones)
    ("Réservation automatique désactivée.", "الحجز التلقائي معطّل."),
    ("Aucun compte connecté. Ouvrez WebEtu Resto pour vous reconnecter.",
     "لا يوجد حساب متصل. افتح WebEtu Resto لإعادة تسجيل الدخول."),
    ("Session 2FA expirée : ouvrez WebEtu Resto et saisissez votre code Authenticator à 6 chiffres pour réactiver la réservation automatique.",
     "انتهت جلسة 2FA: افتح WebEtu Resto وأدخل رمز المصادقة المكوّن من 6 أرقام لإعادة تفعيل الحجز التلقائي."),
    ("Identifiants invalides ou session expirée. Ouvrez WebEtu Resto pour vous reconnecter.",
     "بيانات الدخول غير صحيحة أو انتهت الجلسة. افتح WebEtu Resto لإعادة تسجيل الدخول."),
    ("Aucun restaurant universitaire disponible pour votre compte. Choisissez un restaurant dans l'application.",
     "لا يوجد مطعم جامعي متاح لحسابك. اختر مطعماً داخل التطبيق."),
    ("Réservation envoyée mais vérification ONOU interrompue. Nouvelle vérification automatique prévue.",
     "تم إرسال الحجز لكن التحقق من ONOU انقطع. سيتم التحقق مجدداً تلقائياً."),
    # home
    ("Veuillez d'abord sélectionner votre restaurant.", "الرجاء اختيار مطعمك أولاً."),
    ("Veuillez activer au moins un repas.", "الرجاء تفعيل وجبة واحدة على الأقل."),
    ("Pilote automatique activé ! Vérification toutes les 4h + réservation immédiate.",
     "تم تفعيل الطيار الآلي! تحقق كل 4 ساعات + حجز فوري."),
    ("Pilote activé : il réserve pour tous vos comptes à chaque ouverture de l'application.",
     "تم التفعيل: يحجز لكل حساباتك عند كل فتح للتطبيق."),
    ("Pilote automatique mis en pause.", "تم إيقاف الطيار الآلي مؤقتاً."),
    ("Veuillez d'abord sélectionner un restaurant.", "الرجاء اختيار مطعم أولاً."),
    ("Test arrière-plan lancé via Android WorkManager ! Une notification va apparaître dans quelques secondes.",
     "تم إطلاق اختبار الخلفية عبر Android WorkManager! سيظهر إشعار بعد ثوانٍ."),
    ("Autorisation d'arrière-plan", "إذن العمل في الخلفية"),
    ("Pour garantir que WebEtu Resto réserve automatiquement vos repas chaque soir même si vous n'ouvrez pas l'application :",
     "لضمان أن WebEtu Resto يحجز وجباتك تلقائياً كل مساء حتى لو لم تفتح التطبيق:"),
    ("Notifications : pour vous alerter du succès de la réservation.", "الإشعارات: لتنبيهك بنجاح الحجز."),
    ("Batterie sans restriction : pour éviter qu'Android ne bloque la tâche.",
     "البطارية بلا قيود: لمنع أندرويد من إيقاف المهمة."),
    ("Activer les notifications", "تفعيل الإشعارات"),
    ("Autoriser la batterie sans restriction", "السماح للبطارية بلا قيود"),
    ("Autoriser le démarrage automatique (Xiaomi / OEM)", "السماح بالتشغيل التلقائي (Xiaomi / OEM)"),
    ("Plus tard", "لاحقاً"),
    ("Préférences enregistrées et synchronisées avec le pilote automatique !",
     "تم حفظ التفضيلات ومزامنتها مع الطيار الآلي!"),
    ("Chargement des restaurants en cours...", "جارٍ تحميل المطاعم..."),
    ("Actualisation des restaurants...", "جارٍ تحديث المطاعم..."),
    ("Choisir un Restaurant Universitaire", "اختر مطعماً جامعياً"),
    ("Rechercher par nom ou numéro...", "ابحث بالاسم أو الرقم..."),
    ("Veuillez sélectionner un restaurant.", "الرجاء اختيار مطعم."),
    ("Veuillez sélectionner au moins un repas.", "الرجاء اختيار وجبة واحدة على الأقل."),
    ("Annuler cette réservation ?", "إلغاء هذا الحجز؟"),
    ("Non", "لا"),
    ("Oui, annuler", "نعم، ألغِ"),
    ("Réservation annulée.", "تم إلغاء الحجز."),
    ("VOTRE PILOTE AUTOMATIQUE", "طيارك الآلي"),
    ("VOTRE SUIVI AU QUOTIDIEN", "متابعتك اليومية"),
    ("Automatisation", "الأتمتة"),
    ("Historique", "السجل"),
    ("Actualiser", "تحديث"),
    ("Se déconnecter", "تسجيل الخروج"),
    ("Réservation Automatique", "الحجز التلقائي"),
    ("Réservation automatique", "الحجز التلقائي"),
    ("Active · On s'occupe de vos repas.", "مفعّل · نتكفل بوجباتك."),
    ("En pause · Activez pour automatiser.", "متوقف · فعّل للأتمتة."),
    ("Vos repas", "وجباتك"),
    ("Choisissez les repas à réserver chaque jour.", "اختر الوجبات التي تريد حجزها كل يوم."),
    ("Petit-déjeuner", "فطور"),
    ("Déjeuner", "غداء"),
    ("Dîner", "عشاء"),
    ("Les jours de la semaine", "أيام الأسبوع"),
    ("Samedi", "السبت"),
    ("Dimanche", "الأحد"),
    ("Lundi", "الاثنين"),
    ("Mardi", "الثلاثاء"),
    ("Mercredi", "الأربعاء"),
    ("Jeudi", "الخميس"),
    ("Vendredi", "الجمعة"),
    ("Votre restaurant", "مطعمك"),
    ("Sélectionner un restaurant...", "اختر مطعماً..."),
    ("Enregistrer mes préférences", "حفظ تفضيلاتي"),
    ("Réservation & vérification...", "جارٍ الحجز والتحقق..."),
    ("Réserver & vérifier maintenant", "احجز وتحقق الآن"),
    ("Fiabilité en arrière-plan (vérification toutes les 4h)", "الموثوقية في الخلفية (تحقق كل 4 ساعات)"),
    ("Sans réseau ? Rien n'est perdu : Android relance la tâche dès le retour d'Internet et vérifie vos repas directement sur ONOU.",
     "بلا إنترنت؟ لا شيء يضيع: يعيد أندرويد تشغيل المهمة بمجرد عودة الإنترنت ويتحقق من وجباتك مباشرة على ONOU."),
    ("Planificateur actif ✓", "المجدوِل نشط ✓"),
    ("Planification...", "جارٍ الجدولة..."),
    ("Planificateur en pause", "المجدوِل متوقف"),
    ("Notifications ✓", "الإشعارات ✓"),
    ("Activer notifications !", "فعّل الإشعارات!"),
    ("Batterie libre ✓", "البطارية حرة ✓"),
    ("Autoriser batterie !", "اسمح للبطارية!"),
    ("Test en cours...", "جارٍ الاختبار..."),
    ("Tester l'arrière-plan (notif)", "اختبار الخلفية (إشعار)"),
    ("Démarrage auto", "التشغيل التلقائي"),
    ("Du dimanche au jeudi · week-end désactivé", "من الأحد إلى الخميس · العطلة معطّلة"),
    ("Tous les jours de la semaine (7j/7)", "كل أيام الأسبوع (7/7)"),
    ("repas réservés ce mois-ci", "وجبات محجوزة هذا الشهر"),
    ("Dernière synchro", "آخر مزامنة"),
    ("Aucune synchro auto", "لا توجد مزامنة تلقائية"),
    ("Tous", "الكل"),
    ("Réservés", "المحجوزة"),
    ("À vérifier", "للتحقق"),
    ("Aucun repas réservé pour le moment", "لا توجد وجبات محجوزة حالياً"),
    ("Activez l'auto-réservation pour programmer vos repas.", "فعّل الحجز التلقائي لبرمجة وجباتك."),
    ("Aujourd'hui", "اليوم"),
    ("Demain", "غداً"),
    ("déjeuner", "غداء"),
    ("dîner", "عشاء"),
    ("Repas", "وجبة"),
    ("Restaurant", "مطعم"),
    ("✓ Réservé", "✓ محجوز"),
    ("Annuler", "إلغاء"),
    ("Auto", "تلقائي"),
    # new strings (accounts)
    ("Jusqu'à 3 comptes · le pilote réserve pour tous à chaque ouverture.",
     "حتى 3 حسابات · يحجز الطيار لجميعها عند كل فتح للتطبيق."),
    ("Réserver pour tous les comptes", "احجز لكل الحسابات"),
    ("Comptes", "الحسابات"),
    ("Ajouter un compte", "إضافة حساب"),
    ("Limite de 3 comptes atteinte.", "تم بلوغ حد 3 حسابات."),
    ("Résultats par compte", "النتائج حسب الحساب"),
    ("Supprimer ce compte ?", "حذف هذا الحساب؟"),
    ("Supprimer", "حذف"),
    ("Langue", "اللغة"),
    ("Activez « Se souvenir de moi » pour gérer plusieurs comptes.",
     "فعّل «تذكرني» لإدارة عدة حسابات."),
    ("Vérifiez vos autres comptes (menu Comptes).", "تحقق من حساباتك الأخرى (قائمة الحسابات)."),
]

keys = [k for k, _ in DICT]
assert len(keys) == len(set(keys)), 'duplicate dictionary keys'
DICT_DART = ',\n'.join('  %s: %s' % (dq(k), dq(v)) for k, v in DICT) + ','

I18N = r'''import 'package:flutter/material.dart' hide Text;
import 'package:flutter/material.dart' as m show Text;
import 'package:intl/date_symbol_data_local.dart';
import 'package:intl/intl.dart' show DateFormat;
import 'package:shared_preferences/shared_preferences.dart';

/// App language (Arabic / French) kept in memory + SharedPreferences.
class AppLang {
  static final ValueNotifier<String> lang = ValueNotifier<String>('ar');
  static const String _key = 'webetu_lang';
  static String _arLocale = 'ar_DZ';
  static bool _arReady = false;

  static bool get isAr => lang.value == 'ar';
  static String get dateLocale => (isAr && _arReady) ? _arLocale : 'fr_FR';

  static Future<void> init() async {
    try {
      await initializeDateFormatting('ar_DZ', null);
      if (DateFormat.localeExists('ar_DZ')) {
        _arLocale = 'ar_DZ';
        _arReady = true;
      }
    } catch (_) {}
    if (!_arReady) {
      try {
        await initializeDateFormatting('ar', null);
        if (DateFormat.localeExists('ar')) {
          _arLocale = 'ar';
          _arReady = true;
        }
      } catch (_) {}
    }
    try {
      final prefs = await SharedPreferences.getInstance();
      lang.value = prefs.getString(_key) ?? 'ar';
    } catch (_) {}
  }

  static Future<void> set(String code) async {
    lang.value = code;
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString(_key, code);
    } catch (_) {}
  }
}

/// Drop-in replacement for Flutter's Text: translates French strings to Arabic when needed.
class Text extends StatelessWidget {
  const Text(
    this.data, {
    super.key,
    this.style,
    this.textAlign,
    this.maxLines,
    this.overflow,
    this.softWrap,
    this.textDirection,
  });

  final String data;
  final TextStyle? style;
  final TextAlign? textAlign;
  final int? maxLines;
  final TextOverflow? overflow;
  final bool? softWrap;
  final TextDirection? textDirection;

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<String>(
      valueListenable: AppLang.lang,
      builder: (context, lang, child) => m.Text(
        tr(data),
        style: style,
        textAlign: textAlign,
        maxLines: maxLines,
        overflow: overflow,
        softWrap: softWrap,
        textDirection: textDirection,
      ),
    );
  }
}

/// Arabic / French switch.
class LanguageToggle extends StatelessWidget {
  const LanguageToggle({super.key});

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<String>(
      valueListenable: AppLang.lang,
      builder: (context, lang, child) => SegmentedButton<String>(
        showSelectedIcon: false,
        segments: const [
          ButtonSegment<String>(value: 'ar', label: m.Text('العربية')),
          ButtonSegment<String>(value: 'fr', label: m.Text('Français')),
        ],
        selected: {lang},
        onSelectionChanged: (s) => AppLang.set(s.first),
      ),
    );
  }
}

String tr(String s) {
  if (!AppLang.isAr) return s;
  final key = s.replaceAll('\u2019', "'");
  final exact = _ar[key];
  if (exact != null) return exact;
  for (final r in _rules) {
    final mt = r.re.firstMatch(key);
    if (mt != null) return r.build(mt);
  }
  return s;
}

String _meals(String s) => s
    .replaceAll('Petit-déjeuner', 'فطور')
    .replaceAll('Petit-déj', 'فطور')
    .replaceAll('Déjeuner', 'غداء')
    .replaceAll('Dîner', 'عشاء')
    .replaceAll('Repas', 'وجبة');

class _Rule {
  _Rule(this.re, this.build);
  final RegExp re;
  final String Function(Match) build;
}

final List<_Rule> _rules = [
  _Rule(RegExp(r'^✓ (.*)$', dotAll: true), (mt) => '✓ ${tr(mt[1]!)}'),
  _Rule(RegExp(r'^Exception: (.*)$', dotAll: true), (mt) => tr(mt[1]!)),
  _Rule(RegExp(r'^Erreur de chargement des restaurants: (.*)$', dotAll: true), (mt) => 'خطأ في تحميل المطاعم: ${mt[1]}'),
  _Rule(RegExp(r'^Erreur de chargement des réservations: (.*)$', dotAll: true), (mt) => 'خطأ في تحميل الحجوزات: ${mt[1]}'),
  _Rule(RegExp(r'^Erreur lors du lancement du test : (.*)$', dotAll: true), (mt) => 'خطأ أثناء إطلاق الاختبار : ${mt[1]}'),
  _Rule(RegExp(r'^Erreur lors de la réservation : (.*)$', dotAll: true), (mt) => 'خطأ أثناء الحجز : ${mt[1]}'),
  _Rule(RegExp(r"^Erreur lors de l'annulation : (.*)$", dotAll: true), (mt) => 'خطأ أثناء الإلغاء : ${mt[1]}'),
  _Rule(RegExp(r'^Restaurant sélectionné : (.*)$'), (mt) => 'المطعم المختار : ${mt[1]}'),
  _Rule(RegExp(r'^Voulez-vous vraiment annuler votre repas pour (.*) le (.*) \?$'),
      (mt) => 'هل تريد فعلاً إلغاء وجبتك (${_meals(mt[1]!)}) بتاريخ ${mt[2]} ؟'),
  _Rule(RegExp(r'^Dernière vérification : (.*)$'), (mt) => 'آخر تحقق : ${mt[1]}'),
  _Rule(RegExp(r'^(\d+) jour\(s\) actif\(s\) par semaine$'), (mt) => '${mt[1]} أيام نشطة في الأسبوع'),
  _Rule(RegExp(r'^Comptes \((\d+)/(\d+)\)$'), (mt) => 'الحسابات (${mt[1]}/${mt[2]})'),
  _Rule(RegExp(r'^(\d+) repas réservé\(s\) pour vos autres comptes\.$'), (mt) => '${mt[1]} وجبة محجوزة لحساباتك الأخرى.'),
  _Rule(RegExp(r'^(\d+) repas réservé\(s\) et confirmé\(s\) sur ONOU : (.*) \((\d+)/(\d+)\)\.$', dotAll: true),
      (mt) => '${mt[1]} وجبة محجوزة ومؤكدة على ONOU : ${_meals(mt[2]!)} (${mt[3]}/${mt[4]}).'),
  _Rule(RegExp(r'^Tous vos repas à venir sont confirmés sur ONOU \((\d+)/(\d+)\)\.$'),
      (mt) => 'جميع وجباتك القادمة مؤكدة على ONOU (${mt[1]}/${mt[2]}).'),
  _Rule(RegExp(r'^(\d+)/(\d+) repas confirmés sur ONOU \(les jours suivants ouvriront bientôt\)\.$'),
      (mt) => '${mt[1]}/${mt[2]} وجبات مؤكدة على ONOU (الأيام التالية ستُفتح قريباً).'),
  _Rule(RegExp(r'^Attention : (\d+) repas de demain non confirmé\(s\) \((.*)\)\.$', dotAll: true),
      (mt) => 'تنبيه : ${mt[1]} وجبة لغد غير مؤكدة (${tr(mt[2]!)}).'),
  _Rule(RegExp(r'^Aucun repas confirmé : (.*)$', dotAll: true), (mt) => 'لا توجد وجبات مؤكدة : ${tr(mt[1]!)}'),
  _Rule(RegExp(r'^Aucun créneau ouvert pour le moment \((\d+)/(\d+)\)\.$'),
      (mt) => 'لا توجد حصص مفتوحة حالياً (${mt[1]}/${mt[2]}).'),
  _Rule(RegExp(r'^Aucun jour actif dans les (\d+) prochains jours\.$'),
      (mt) => 'لا توجد أيام نشطة خلال ${mt[1]} أيام القادمة.'),
  _Rule(RegExp(r'^Serveur WebEtu/ONOU temporairement indisponible \(HTTP (\d+)\)\. Nouvelle tentative automatique programmée\.$'),
      (mt) => 'خادم WebEtu/ONOU غير متاح مؤقتاً (HTTP ${mt[1]}). تمت جدولة محاولة جديدة.'),
  _Rule(RegExp(r'^Réseau ou serveur indisponible \(.*\)\. Nouvelle tentative automatique programmée\.$', dotAll: true),
      (mt) => 'الشبكة أو الخادم غير متاح. تمت جدولة محاولة جديدة.'),
  _Rule(RegExp(r'^Impossible de récupérer votre restaurant \(.*\)\. Nouvelle tentative programmée\.$', dotAll: true),
      (mt) => 'تعذّر جلب مطعمك. تمت جدولة محاولة جديدة.'),
  _Rule(RegExp(r'^Erreur réseau: (.*)$', dotAll: true), (mt) => 'خطأ في الشبكة: ${mt[1]}'),
  _Rule(RegExp(r'^Échec de connexion Webetu \((\d+)\):', dotAll: true), (mt) => 'فشل الاتصال بـ Webetu (${mt[1]})'),
  _Rule(RegExp(r'^Impossible de récupérer la liste des restaurants \((\d+)\)$'), (mt) => 'تعذّر جلب قائمة المطاعم (${mt[1]})'),
  _Rule(RegExp(r'^Impossible de récupérer les réservations \((\d+)\)$'), (mt) => 'تعذّر جلب الحجوزات (${mt[1]})'),
  _Rule(RegExp(r"^Impossible d'annuler la réservation \(HTTP (\d+)\)$"), (mt) => 'تعذّر إلغاء الحجز (HTTP ${mt[1]})'),
];

const Map<String, String> _ar = {
@@DICT@@
};
'''.replace('@@DICT@@', DICT_DART)

ACCOUNTS = r'''import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';

import 'reservation_engine.dart';
import 'webetu_api_service.dart';

class Account {
  Account({required this.username, required this.name, required this.snap});

  final String username;
  final String name;
  final Map<String, dynamic> snap;

  Map<String, dynamic> toJson() => {'username': username, 'name': name, 'snap': snap};

  factory Account.fromJson(Map<String, dynamic> j) => Account(
        username: j['username'] as String,
        name: (j['name'] ?? '') as String,
        snap: Map<String, dynamic>.from(j['snap'] as Map),
      );
}

class AccountRunResult {
  AccountRunResult(this.account, this.outcome);
  final Account account;
  final AutoReservationOutcome outcome;
}

/// Keeps up to [maxAccounts] accounts. The "main" SharedPreferences keys always belong to the
/// active account (so the original engine / screens keep working unchanged); the other accounts
/// are stored as snapshots and swapped in only while they are processed or selected.
class AccountsService {
  static const int maxAccounts = 3;
  static const String _kAccounts = 'webetu_accounts';
  static const String _kActive = 'webetu_active_account';
  static const String _kRemember = 'webetu_remember_me';

  static const List<String> _stringKeys = [
    'webetu_username',
    'webetu_password',
    'webetu_progres_token',
    'webetu_onou_token',
    'webetu_student_uuid',
    'webetu_student_context',
  ];
  static const String _kDepot = 'webetu_default_depot';
  static const String _kWindow = 'webetu_auto_window';
  static const String _kMeals = 'webetu_default_meals';
  static const String _kDays = 'webetu_active_days';

  static List<Account> list(SharedPreferences p) {
    final raw = p.getString(_kAccounts);
    if (raw == null || raw.isEmpty) return [];
    try {
      final data = jsonDecode(raw) as List;
      return data.map((e) => Account.fromJson(Map<String, dynamic>.from(e as Map))).toList();
    } catch (_) {
      return [];
    }
  }

  static Future<void> _save(SharedPreferences p, List<Account> accounts) async {
    await p.setString(_kAccounts, jsonEncode(accounts.map((a) => a.toJson()).toList()));
  }

  static Map<String, dynamic> _capture(SharedPreferences p) {
    final m = <String, dynamic>{};
    for (final k in _stringKeys) {
      final v = p.getString(k);
      if (v != null) m[k] = v;
    }
    final depot = p.getInt(_kDepot);
    if (depot != null) m[_kDepot] = depot;
    final window = p.getInt(_kWindow);
    if (window != null) m[_kWindow] = window;
    final meals = p.getStringList(_kMeals);
    if (meals != null) m[_kMeals] = meals;
    final days = p.getStringList(_kDays);
    if (days != null) m[_kDays] = days;
    return m;
  }

  static Future<void> _apply(SharedPreferences p, Map<String, dynamic> m) async {
    for (final k in _stringKeys) {
      final v = m[k];
      if (v is String) {
        await p.setString(k, v);
      } else {
        await p.remove(k);
      }
    }
    final depot = m[_kDepot];
    if (depot is int) {
      await p.setInt(_kDepot, depot);
    } else {
      await p.remove(_kDepot);
    }
    final window = m[_kWindow];
    if (window is int) {
      await p.setInt(_kWindow, window);
    } else {
      await p.remove(_kWindow);
    }
    final meals = m[_kMeals];
    if (meals is List) {
      await p.setStringList(_kMeals, meals.map((e) => e.toString()).toList());
    } else {
      await p.remove(_kMeals);
    }
    final days = m[_kDays];
    if (days is List) {
      await p.setStringList(_kDays, days.map((e) => e.toString()).toList());
    } else {
      await p.remove(_kDays);
    }
    await p.setBool(_kRemember, true);
  }

  /// Forget restaurant / meals / days so a brand-new account starts from defaults.
  static Future<void> clearAccountSettings(SharedPreferences p) async {
    await p.remove(_kDepot);
    await p.remove(_kWindow);
    await p.remove(_kMeals);
    await p.remove(_kDays);
  }

  /// Stores the main keys as this account's slot and marks it active. False if the limit is hit.
  static Future<bool> saveCurrent(SharedPreferences p, {required String name}) async {
    final username = p.getString('webetu_username');
    if (username == null || username.isEmpty) return false;
    final accounts = list(p);
    final i = accounts.indexWhere((a) => a.username == username);
    final shownName = name.isNotEmpty ? name : (i >= 0 ? accounts[i].name : username);
    final acc = Account(username: username, name: shownName, snap: _capture(p));
    if (i >= 0) {
      accounts[i] = acc;
    } else {
      if (accounts.length >= maxAccounts) return false;
      accounts.add(acc);
    }
    await _save(p, accounts);
    await p.setString(_kActive, username);
    return true;
  }

  /// Copies the current main keys into the active account's slot.
  static Future<void> syncActive(SharedPreferences p) async {
    final username = p.getString('webetu_username');
    if (username == null || username.isEmpty) return;
    final accounts = list(p);
    final i = accounts.indexWhere((a) => a.username == username);
    if (i < 0) return;
    accounts[i] = Account(username: username, name: accounts[i].name, snap: _capture(p));
    await _save(p, accounts);
  }

  static Future<bool> switchTo(SharedPreferences p, String username) async {
    await syncActive(p);
    final accounts = list(p);
    final i = accounts.indexWhere((a) => a.username == username);
    if (i < 0) return false;
    await _apply(p, accounts[i].snap);
    await p.setString(_kActive, username);
    return true;
  }

  static Future<void> remove(SharedPreferences p, String username) async {
    final accounts = list(p)..removeWhere((a) => a.username == username);
    await _save(p, accounts);
    final active = p.getString(_kActive) ?? p.getString('webetu_username');
    if (active == username) {
      if (accounts.isNotEmpty) {
        await _apply(p, accounts.first.snap);
        await p.setString(_kActive, accounts.first.username);
      } else {
        await _apply(p, <String, dynamic>{});
        await p.remove(_kActive);
        await p.setBool(_kRemember, false);
      }
    }
  }

  /// Runs the reservation engine for every account (one after the other).
  static Future<List<AccountRunResult>> runAll({
    required SharedPreferences prefs,
    bool skipActive = false,
    bool isManualTest = false,
    NotificationCallback? notify,
  }) async {
    final results = <AccountRunResult>[];
    await syncActive(prefs);
    final activeName = prefs.getString('webetu_username');
    final accounts = list(prefs);

    for (final acc in accounts) {
      if (skipActive && acc.username == activeName) continue;
      try {
        await _apply(prefs, acc.snap);
        final outcome = await ReservationEngine.run(
          prefs: prefs,
          api: WebetuApiService(),
          isManualTest: isManualTest,
          ignoreEnabledCheck: true,
          notify: notify,
        );
        results.add(AccountRunResult(acc, outcome));
      } catch (e) {
        results.add(AccountRunResult(
          acc,
          AutoReservationOutcome(
            shouldRetryLater: true,
            status: 'error',
            summary: 'Erreur réseau: $e',
          ),
        ));
      }
      // keep tokens that were refreshed during the run
      final fresh = list(prefs);
      final j = fresh.indexWhere((a) => a.username == acc.username);
      if (j >= 0) {
        fresh[j] = Account(username: acc.username, name: acc.name, snap: _capture(prefs));
        await _save(prefs, fresh);
      }
    }

    // put the active account back in the main keys
    final fresh = list(prefs);
    final k = fresh.indexWhere((a) => a.username == activeName);
    if (k >= 0) {
      await _apply(prefs, fresh[k].snap);
    }
    return results;
  }

  /// Entry point of the Android background worker: all accounts when there are several.
  static Future<AutoReservationOutcome> runBackground({
    required SharedPreferences prefs,
    bool isManualTest = false,
    NotificationCallback? notify,
  }) async {
    try {
      await prefs.reload();
    } catch (_) {}
    if (list(prefs).length <= 1) {
      return ReservationEngine.run(
        prefs: prefs,
        api: WebetuApiService(),
        isManualTest: isManualTest,
        ignoreEnabledCheck: isManualTest,
        notify: notify,
      );
    }
    final enabled = prefs.getBool('webetu_bg_auto_reserve') ?? false;
    if (!enabled && !isManualTest) {
      return AutoReservationOutcome(
        shouldRetryLater: false,
        status: 'skipped',
        summary: 'Réservation automatique désactivée.',
      );
    }
    final results = await runAll(prefs: prefs, isManualTest: isManualTest, notify: notify);
    final retry = results.any((r) => r.outcome.shouldRetryLater);
    var added = 0;
    for (final r in results) {
      added += r.outcome.newlyReservedCount;
    }
    return AutoReservationOutcome(
      shouldRetryLater: retry,
      status: retry ? 'warning' : 'success',
      summary: results.map((r) => '${r.account.name}: ${r.outcome.summary}').join('\n'),
      newlyReservedCount: added,
    );
  }
}
'''

assert "\'\'\'" not in I18N and "\'\'\'" not in ACCOUNTS

# ---------------------------------------------------------------- write new files
wr('lib/i18n.dart', I18N)
wr('lib/services/accounts_service.dart', ACCOUNTS)

# ---------------------------------------------------------------- main.dart
s = rd('lib/main.dart')
s = sub(s, "import 'package:flutter/material.dart';\n", "import 'package:flutter/material.dart' hide Text;\n")
s = sub(s, "import 'package:intl/date_symbol_data_local.dart';\n",
        "import 'package:intl/date_symbol_data_local.dart';\n\nimport 'i18n.dart';\n")
s = sub(s, "  await initializeDateFormatting('fr_FR', null);\n",
        "  await initializeDateFormatting('fr_FR', null);\n  await AppLang.init();\n")
a = s.index('  @override\n  Widget build(BuildContext context) {\n    const primaryTeal')
b = s.index('class SplashScreen extends StatefulWidget {')
NEW_APP = r'''  @override
  Widget build(BuildContext context) {
    const primaryTeal = Color(0xFF00796B);
    const groupedBackground = Color(0xFFF2F2F7);

    return ValueListenableBuilder<String>(
      valueListenable: AppLang.lang,
      builder: (context, lang, child) => MaterialApp(
        title: 'WebEtu Resto',
        debugShowCheckedModeBanner: false,
        theme: ThemeData(
          useMaterial3: true,
          platform: TargetPlatform.iOS,
          colorScheme: ColorScheme.fromSeed(
            seedColor: primaryTeal,
            primary: primaryTeal,
            secondary: const Color(0xFFF57C00),
            surface: const Color(0xFFFBFBFB),
          ),
          scaffoldBackgroundColor: groupedBackground,
          splashFactory: NoSplash.splashFactory,
          pageTransitionsTheme: const PageTransitionsTheme(
            builders: {
              TargetPlatform.iOS: CupertinoPageTransitionsBuilder(),
              TargetPlatform.android: CupertinoPageTransitionsBuilder(),
            },
          ),
          appBarTheme: const AppBarTheme(
            centerTitle: true,
            elevation: 0,
            scrolledUnderElevation: 0,
            backgroundColor: groupedBackground,
            foregroundColor: Colors.black87,
          ),
          cardTheme: CardThemeData(
            elevation: 0,
            color: Colors.white,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
          ),
          inputDecorationTheme: InputDecorationTheme(
            filled: true,
            fillColor: const Color(0xFFEDEDF2),
            border: OutlineInputBorder(
              borderRadius: BorderRadius.circular(12),
              borderSide: BorderSide.none,
            ),
          ),
        ),
        builder: (context, child) => Directionality(
          textDirection: AppLang.isAr ? TextDirection.rtl : TextDirection.ltr,
          child: child ?? const SizedBox.shrink(),
        ),
        home: SplashScreen(
          prefsService: prefsService,
          apiService: apiService,
        ),
      ),
    );
  }
}

'''
s = s[:a] + NEW_APP + s[b:]
wr('lib/main.dart', s)

# ---------------------------------------------------------------- background_service.dart
s = rd('lib/services/background_service.dart')
s = sub(s, "import 'reservation_engine.dart';\n", "import 'accounts_service.dart';\nimport 'reservation_engine.dart';\n")
s = sub(s, """      final api = WebetuApiService();

      final outcome = await ReservationEngine.run(
        prefs: prefs,
        api: api,
        isManualTest: isManualTest,
        ignoreEnabledCheck: isManualTest,
""", """      final outcome = await AccountsService.runBackground(
        prefs: prefs,
        isManualTest: isManualTest,
""")
s = sub(s, "    if (_initialized) return;\n", "    if (_initialized || Platform.isIOS) return;\n")
s = sub(s, "    await initialize();\n    await Workmanager().registerPeriodicTask(",
        "    if (Platform.isIOS) return;\n    await initialize();\n    await Workmanager().registerPeriodicTask(")
s = sub(s, "    await initialize();\n    await Workmanager().cancelByUniqueName(kDailyReservationTask);",
        "    if (Platform.isIOS) return;\n    await initialize();\n    await Workmanager().cancelByUniqueName(kDailyReservationTask);")
s = sub(s, "    await initialize();\n    await Workmanager().registerOneOffTask(\n      kImmediateSyncTask,",
        "    if (Platform.isIOS) return;\n    await initialize();\n    await Workmanager().registerOneOffTask(\n      kImmediateSyncTask,")
s = sub(s, "    await initialize();\n    await Workmanager().registerOneOffTask(\n      kManualTestTask,",
        "    if (Platform.isIOS) return;\n    await initialize();\n    await Workmanager().registerOneOffTask(\n      kManualTestTask,")
s = sub(s, "    try {\n      await initialize();\n      return await Workmanager().isScheduledByUniqueName(kDailyReservationTask);",
        "    try {\n      if (Platform.isIOS) return false;\n      await initialize();\n      return await Workmanager().isScheduledByUniqueName(kDailyReservationTask);")
wr('lib/services/background_service.dart', s)

# ---------------------------------------------------------------- login_screen.dart
s = rd('lib/screens/login_screen.dart')
s = sub(s, "import 'package:flutter/material.dart';\nimport '../services/webetu_api_service.dart';\n",
        "import 'package:flutter/material.dart' hide Text;\nimport 'package:shared_preferences/shared_preferences.dart';\nimport '../i18n.dart';\nimport '../services/accounts_service.dart';\nimport '../services/webetu_api_service.dart';\n")
s = sub(s, """  final PreferencesService prefsService;

  const LoginScreen({
    super.key,
    required this.apiService,
    required this.prefsService,
  });
""", """  final PreferencesService prefsService;
  final bool addMode;

  const LoginScreen({
    super.key,
    required this.apiService,
    required this.prefsService,
    this.addMode = false,
  });
""")
s = sub(s, "    if (remember && savedUser != null && savedPass != null) {",
        "    if (!widget.addMode && remember && savedUser != null && savedPass != null) {")
s = sub(s, "    super.initState();\n    _loadSavedCredentials();\n  }\n",
        "    super.initState();\n    AppLang.lang.addListener(_onLang);\n    _loadSavedCredentials();\n  }\n\n  void _onLang() {\n    if (mounted) setState(() {});\n  }\n")
s = sub(s, "    _mfaController.dispose();\n    super.dispose();",
        "    _mfaController.dispose();\n    AppLang.lang.removeListener(_onLang);\n    super.dispose();")
s = sub(s, "      // Save or clear credentials\n      await widget.prefsService.saveCredentials(",
        """      final remember = _rememberMe || widget.addMode;
      final rawPrefs = await SharedPreferences.getInstance();
      if (widget.addMode) {
        await AccountsService.clearAccountSettings(rawPrefs);
      }

      // Save or clear credentials
      await widget.prefsService.saveCredentials(""")
s = sub(s, "        rememberMe: _rememberMe,\n      );", "        rememberMe: remember,\n      );")
s = sub(s, "      if (_rememberMe &&\n          widget.apiService.progresToken != null &&",
        "      if (remember &&\n          widget.apiService.progresToken != null &&")
s = sub(s, """      }

      if (!mounted) return;

      Navigator.pushReplacement(
        context,
        MaterialPageRoute(
          builder: (_) => HomeScreen(
            apiService: widget.apiService,
            prefsService: widget.prefsService,
            studentContext: studentCtx,
          ),
        ),
      );""", """      }

      if (remember) {
        await AccountsService.saveCurrent(rawPrefs, name: studentCtx.studentName);
      }

      if (!mounted) return;

      final homeRoute = MaterialPageRoute(
        builder: (_) => HomeScreen(
          apiService: widget.apiService,
          prefsService: widget.prefsService,
          studentContext: studentCtx,
        ),
      );
      if (widget.addMode) {
        Navigator.pushAndRemoveUntil(context, homeRoute, (route) => false);
      } else {
        Navigator.pushReplacement(context, homeRoute);
      }""")
s = sub(s, "                    // Header Logo & Titles\n", """                    Row(
                      children: [
                        if (widget.addMode)
                          TextButton.icon(
                            onPressed: () => Navigator.of(context).pop(),
                            icon: const Icon(Icons.arrow_back_ios_new_rounded, size: 14),
                            label: const Text('Retour'),
                          ),
                        const Spacer(),
                        const LanguageToggle(),
                      ],
                    ),
                    const SizedBox(height: 8),

                    // Header Logo & Titles
""")
s, n1 = re.subn(r"(labelText|hintText): ('(?:[^'\\\n]|\\.)*')", r"\1: tr(\2)", s)
assert n1 == 5, n1
s, n2 = re.subn(r"return ('(?:[^'\\\n]|\\.)*');", r"return tr(\1);", s)
assert n2 == 2, n2
wr('lib/screens/login_screen.dart', s)

# ---------------------------------------------------------------- home_screen.dart
s = rd('lib/screens/home_screen.dart')
s = sub(s, "import 'package:flutter/material.dart';\n",
        "import 'dart:io' show Platform;\nimport 'package:flutter/material.dart' hide Text;\n")
s = sub(s, "import 'login_screen.dart';\n",
        "import 'login_screen.dart';\nimport '../i18n.dart';\nimport '../services/accounts_service.dart';\nimport '../main.dart' show SplashScreen;\n")
s = sub(s, "  String? _lastExecutionSummary;\n",
        "  String? _lastExecutionSummary;\n  bool _didAutoRunAll = false;\n  bool _isRunningAll = false;\n")
s = sub(s, "    WidgetsBinding.instance.addObserver(this);\n    _selectedMeals.clear();",
        "    WidgetsBinding.instance.addObserver(this);\n    AppLang.lang.addListener(_onLang);\n    _registerAccount();\n    _selectedMeals.clear();")
s = sub(s, "    WidgetsBinding.instance.removeObserver(this);\n    super.dispose();",
        "    WidgetsBinding.instance.removeObserver(this);\n    AppLang.lang.removeListener(_onLang);\n    super.dispose();")
s = sub(s, "    await _runForegroundSafetyNetIfNeeded();\n  }",
        "    await _runForegroundSafetyNetIfNeeded();\n    await _autoRunOtherAccounts();\n  }")
s = sub(s, "      _showSnackbar('Pilote automatique activé ! Vérification toutes les 4h + réservation immédiate.');",
        """      _showSnackbar(
        Platform.isIOS
            ? "Pilote activé : il réserve pour tous vos comptes à chaque ouverture de l'application."
            : 'Pilote automatique activé ! Vérification toutes les 4h + réservation immédiate.',
      );""")
s = sub(s, "            _buildBackgroundHealthCard(),\n",
        "            if (!Platform.isIOS) _buildBackgroundHealthCard(),\n")
s = sub(s, "DateFormat('EEEE d MMMM', 'fr_FR')", "DateFormat('EEEE d MMMM', AppLang.dateLocale)")
s = sub(s, "hintText: 'Rechercher par nom ou numéro...',", "hintText: tr('Rechercher par nom ou numéro...'),")
s = sub(s, """          IconButton(
            icon: const Icon(Icons.refresh_rounded, color: Color(0xFF00796B)),""",
        """          IconButton(
            icon: const Icon(Icons.people_alt_rounded, color: Color(0xFF00796B)),
            tooltip: tr('Comptes'),
            onPressed: _showAccountsSheet,
          ),
          IconButton(
            icon: const Icon(Icons.refresh_rounded, color: Color(0xFF00796B)),""")
s, n3 = re.subn(r"tooltip: '([^'\\\n]*)',", lambda mt: "tooltip: tr('%s')," % mt.group(1), s)
assert n3 == 3, n3
s = sub(s, "0xFFF8F9FA", "0xFFF2F2F7", 4)
s, n4 = re.subn(r"\n[ \t]*fontFamily: 'Inter',", "", s)
assert n4 == 2, n4
s, n5 = re.subn(r"(?<![A-Za-z.])Switch\(", "Switch.adaptive(", s)
assert n5 == 2, n5
s, n6 = re.subn(r"CircularProgressIndicator\(", "CircularProgressIndicator.adaptive(", s)
assert n6 == 3, n6
s = sub(s, "AlertDialog(", "AlertDialog.adaptive(")

a = s.index('  void _handleLogout() {')
b = s.index('  @override\n  Widget build(BuildContext context) {\n    return Scaffold(')
ACCOUNTS_BLOCK = r'''  // ==========================================
  // MULTI-ACCOUNT (max 3) + LANGUAGE
  // ==========================================
  void _onLang() {
    if (mounted) setState(() {});
  }

  Future<void> _registerAccount() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await AccountsService.saveCurrent(prefs, name: widget.studentContext.studentName);
    } catch (_) {}
  }

  void _openSplash() {
    Navigator.pushAndRemoveUntil(
      context,
      MaterialPageRoute(
        builder: (_) => SplashScreen(
          prefsService: widget.prefsService,
          apiService: widget.apiService,
        ),
      ),
      (route) => false,
    );
  }

  Future<void> _switchAccount(String username) async {
    final prefs = await SharedPreferences.getInstance();
    final ok = await AccountsService.switchTo(prefs, username);
    if (!ok || !mounted) return;
    _openSplash();
  }

  Future<void> _addAccount() async {
    final prefs = await SharedPreferences.getInstance();
    await _persistCurrentConfigAndSession();
    await AccountsService.syncActive(prefs);
    if (AccountsService.list(prefs).isEmpty) {
      _showSnackbar('Activez « Se souvenir de moi » pour gérer plusieurs comptes.', isError: true);
      return;
    }
    if (AccountsService.list(prefs).length >= AccountsService.maxAccounts) {
      _showSnackbar('Limite de 3 comptes atteinte.', isError: true);
      return;
    }
    if (!mounted) return;
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => LoginScreen(
          apiService: widget.apiService,
          prefsService: widget.prefsService,
          addMode: true,
        ),
      ),
    );
  }

  Future<void> _confirmRemoveAccount(Account a) async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog.adaptive(
        title: const Text('Supprimer ce compte ?'),
        content: Text(a.name.isNotEmpty ? a.name : a.username),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Non')),
          TextButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Supprimer')),
        ],
      ),
    );
    if (ok != true || !mounted) return;
    final prefs = await SharedPreferences.getInstance();
    if (prefs.getString('webetu_username') == a.username) {
      await _handleLogout();
    } else {
      await AccountsService.remove(prefs, a.username);
    }
  }

  Future<void> _runAllAccounts() async {
    if (_isRunningAll) return;
    setState(() => _isRunningAll = true);
    try {
      await _persistCurrentConfigAndSession();
      final prefs = await SharedPreferences.getInstance();
      final results = await AccountsService.runAll(prefs: prefs);
      await widget.prefsService.reload();
      await _loadReservations(silent: true);
      if (mounted) _showRunResults(results);
    } catch (e) {
      _showSnackbar('Erreur lors de la réservation : $e', isError: true);
    } finally {
      if (mounted) setState(() => _isRunningAll = false);
    }
  }

  /// When the autopilot is ON, every other account is also booked each time the app opens.
  Future<void> _autoRunOtherAccounts() async {
    if (_didAutoRunAll || !_isBackgroundEnabled) return;
    try {
      final prefs = await SharedPreferences.getInstance();
      if (AccountsService.list(prefs).length < 2) return;
      _didAutoRunAll = true;
      await _persistCurrentConfigAndSession();
      final results = await AccountsService.runAll(prefs: prefs, skipActive: true);
      await widget.prefsService.reload();
      if (!mounted || results.isEmpty) return;
      var added = 0;
      for (final r in results) {
        added += r.outcome.newlyReservedCount;
      }
      if (results.any((r) => r.outcome.status == 'error')) {
        _showSnackbar('Vérifiez vos autres comptes (menu Comptes).', isError: true);
      } else if (added > 0) {
        _showSnackbar('✓ $added repas réservé(s) pour vos autres comptes.');
      }
    } catch (_) {}
  }

  void _showRunResults(List<AccountRunResult> results) {
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.white,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (ctx) => SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 16, 20, 16),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Résultats par compte',
                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18),
              ),
              const SizedBox(height: 12),
              for (final r in results) ...[
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(
                      r.outcome.status == 'success' ? Icons.check_circle_rounded : Icons.error_outline_rounded,
                      size: 20,
                      color: r.outcome.status == 'success' ? const Color(0xFF00796B) : const Color(0xFFC62828),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            r.account.name.isNotEmpty ? r.account.name : r.account.username,
                            style: const TextStyle(fontWeight: FontWeight.w600),
                          ),
                          const SizedBox(height: 2),
                          Text(
                            r.outcome.summary,
                            style: const TextStyle(fontSize: 12, color: Color(0xFF637571)),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _showAccountsSheet() async {
    final prefs = await SharedPreferences.getInstance();
    await _persistCurrentConfigAndSession();
    await AccountsService.syncActive(prefs);
    if (!mounted) return;
    final accounts = AccountsService.list(prefs);
    final active = prefs.getString('webetu_username');
    final canAdd = accounts.length < AccountsService.maxAccounts;
    await showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.white,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (ctx) => SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 16, 20, 12),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                'Comptes (${accounts.length}/${AccountsService.maxAccounts})',
                style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18),
              ),
              const SizedBox(height: 4),
              const Text(
                "Jusqu'à 3 comptes · le pilote réserve pour tous à chaque ouverture.",
                style: TextStyle(fontSize: 12, color: Color(0xFF637571)),
              ),
              const SizedBox(height: 8),
              for (final a in accounts)
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: Icon(
                    a.username == active ? Icons.check_circle_rounded : Icons.person_outline_rounded,
                    color: a.username == active ? const Color(0xFF00796B) : const Color(0xFF637571),
                  ),
                  title: Text(
                    a.name.isNotEmpty ? a.name : a.username,
                    style: const TextStyle(fontWeight: FontWeight.w600),
                  ),
                  subtitle: Text(a.username),
                  onTap: a.username == active
                      ? null
                      : () {
                          Navigator.pop(ctx);
                          _switchAccount(a.username);
                        },
                  trailing: IconButton(
                    icon: const Icon(Icons.delete_outline_rounded, color: Color(0xFFC62828)),
                    onPressed: () {
                      Navigator.pop(ctx);
                      _confirmRemoveAccount(a);
                    },
                  ),
                ),
              const SizedBox(height: 8),
              FilledButton.icon(
                onPressed: _isRunningAll
                    ? null
                    : () {
                        Navigator.pop(ctx);
                        _runAllAccounts();
                      },
                icon: const Icon(Icons.bolt_rounded),
                label: const Text('Réserver pour tous les comptes'),
              ),
              const SizedBox(height: 8),
              OutlinedButton.icon(
                onPressed: canAdd
                    ? () {
                        Navigator.pop(ctx);
                        _addAccount();
                      }
                    : null,
                icon: const Icon(Icons.person_add_alt_1_rounded),
                label: Text(canAdd ? 'Ajouter un compte' : 'Limite de 3 comptes atteinte.'),
              ),
              const SizedBox(height: 12),
              const Row(
                children: [
                  Text('Langue'),
                  Spacer(),
                  LanguageToggle(),
                ],
              ),
              TextButton(
                onPressed: () {
                  Navigator.pop(ctx);
                  _handleLogout();
                },
                child: const Text('Se déconnecter'),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _handleLogout() async {
    final prefs = await SharedPreferences.getInstance();
    final username = prefs.getString('webetu_username');
    if (username != null && username.isNotEmpty) {
      await AccountsService.remove(prefs, username);
      if (AccountsService.list(prefs).isNotEmpty) {
        if (!mounted) return;
        _openSplash();
        return;
      }
    }
    widget.apiService.logout();
    await widget.prefsService.clearCredentials();
    await widget.prefsService.setBackgroundAutoReserveEnabled(false);
    await BackgroundReservationService.disableDailyReservation();
    if (!mounted) return;
    Navigator.pushReplacement(
      context,
      MaterialPageRoute(
        builder: (_) => LoginScreen(
          apiService: widget.apiService,
          prefsService: widget.prefsService,
        ),
      ),
    );
  }

'''
s = s[:a] + ACCOUNTS_BLOCK + s[b:]
wr('lib/screens/home_screen.dart', s)

print('patch applied OK')
