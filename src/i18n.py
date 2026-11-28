"""
Settings window translations.

English is the source language: every text in SettingsWindow.py is written in
English and looked up here by that exact string. A missing entry falls back to
English, so a new setting never shows an empty label. tests/test_i18n.py checks
that every Settings text has all 8 translations with matching {placeholders}.
"""

import ctypes
import logging
import string

logger = logging.getLogger("OLED Customizer.i18n")

SUPPORTED_LANGUAGES = ("EN", "PL", "DE", "ES", "FR", "IT", "PT", "TR", "NL")
_ORDER = ("PL", "DE", "ES", "FR", "IT", "PT", "TR", "NL")

# Windows primary language id -> supported language
_WINDOWS_PRIMARY = {0x09: "EN", 0x15: "PL", 0x07: "DE", 0x0A: "ES", 0x0C: "FR",
                    0x10: "IT", 0x16: "PT", 0x1F: "TR", 0x13: "NL"}

# Texts that stay as they are in every language (units, names from the Spotify /
# Discord developer portals that users have to match).
NEUTRAL = frozenset({
    "500ms", "2s", "3s", "5s", "10s",
    "Spotify Client ID", "Spotify Client Secret", "Redirect URI",
    "Discord App ID", "Discord Client Secret",
})

# English text -> (PL, DE, ES, FR, IT, PT, TR, NL)
_TABLE = {
    # --- navigation / window ------------------------------------------------------
    "General": ("Ogólne", "Allgemein", "General", "Général", "Generale", "Geral", "Genel", "Algemeen"),
    "Display": ("Wyświetlacz", "Anzeige", "Pantalla", "Affichage", "Display", "Tela", "Ekran", "Weergave"),
    "Lighting": ("Podświetlenie", "Beleuchtung", "Iluminación", "Éclairage", "Illuminazione", "Iluminação", "Aydınlatma", "Verlichting"),
    "AFK Mode": ("Tryb AFK", "AFK-Modus", "Modo AFK", "Mode AFK", "Modalità AFK", "Modo AFK", "AFK Modu", "AFK-modus"),
    "Multimedia": ("Multimedia", "Multimedia", "Multimedia", "Multimédia", "Multimedia", "Multimídia", "Multimedya", "Multimedia"),
    "Hotkeys": ("Skróty", "Tastenkürzel", "Atajos", "Raccourcis", "Scorciatoie", "Atalhos", "Kısayollar", "Sneltoetsen"),
    "Advanced": ("Zaawansowane", "Erweitert", "Avanzado", "Avancé", "Avanzate", "Avançado", "Gelişmiş", "Geavanceerd"),
    "Backups": ("Kopie zapasowe", "Backups", "Copias de seguridad", "Sauvegardes", "Backup", "Backups", "Yedekler", "Back-ups"),
    "Logs": ("Logi", "Protokolle", "Registros", "Journaux", "Log", "Logs", "Günlükler", "Logboeken"),
    "SAVE": ("ZAPISZ", "SPEICHERN", "GUARDAR", "ENREGISTRER", "SALVA", "SALVAR", "KAYDET", "OPSLAAN"),
    "v{version} • Author: gizmous\nOriginal: 0z-zy / Firewee": (
        "v{version} • Autor: gizmous\nOryginał: 0z-zy / Firewee",
        "v{version} • Autor: gizmous\nOriginal: 0z-zy / Firewee",
        "v{version} • Autor: gizmous\nOriginal: 0z-zy / Firewee",
        "v{version} • Auteur : gizmous\nOriginal : 0z-zy / Firewee",
        "v{version} • Autore: gizmous\nOriginale: 0z-zy / Firewee",
        "v{version} • Autor: gizmous\nOriginal: 0z-zy / Firewee",
        "v{version} • Yazar: gizmous\nOrijinal: 0z-zy / Firewee",
        "v{version} • Auteur: gizmous\nOrigineel: 0z-zy / Firewee",
    ),

    # --- General ------------------------------------------------------------------
    "⚙️ General Settings": ("⚙️ Ustawienia ogólne", "⚙️ Allgemeine Einstellungen", "⚙️ Ajustes generales", "⚙️ Paramètres généraux", "⚙️ Impostazioni generali", "⚙️ Configurações gerais", "⚙️ Genel ayarlar", "⚙️ Algemene instellingen"),
    "Settings Language": ("Język ustawień", "Sprache der Einstellungen", "Idioma de los ajustes", "Langue des paramètres", "Lingua delle impostazioni", "Idioma das configurações", "Ayarlar dili", "Taal van de instellingen"),
    "Auto (Windows)": ("Automatycznie (Windows)", "Automatisch (Windows)", "Automático (Windows)", "Automatique (Windows)", "Automatico (Windows)", "Automático (Windows)", "Otomatik (Windows)", "Automatisch (Windows)"),
    "Clock Design": ("Wygląd zegara", "Uhrendesign", "Diseño del reloj", "Style de l'horloge", "Stile dell'orologio", "Estilo do relógio", "Saat tasarımı", "Klokontwerp"),
    "Standard": ("Standardowy", "Standard", "Estándar", "Standard", "Standard", "Padrão", "Standart", "Standaard"),
    "Big Timer": ("Duży zegar", "Große Uhr", "Reloj grande", "Grande horloge", "Orologio grande", "Relógio grande", "Büyük saat", "Grote klok"),
    "Date Focused": ("Z datą", "Datum im Fokus", "Fecha destacada", "Date mise en avant", "Data in evidenza", "Data em destaque", "Tarih odaklı", "Datum centraal"),
    "Analog": ("Analogowy", "Analog", "Analógico", "Analogique", "Analogico", "Analógico", "Analog", "Analoog"),
    "Use 24-Hour Format": ("Format 24-godzinny", "24-Stunden-Format", "Formato de 24 horas", "Format 24 heures", "Formato 24 ore", "Formato de 24 horas", "24 saat biçimi", "24-uursnotatie"),
    "Show Seconds": ("Pokazuj sekundy", "Sekunden anzeigen", "Mostrar segundos", "Afficher les secondes", "Mostra i secondi", "Mostrar segundos", "Saniyeleri göster", "Seconden tonen"),
    "OLED Language (Days & Weather)": ("Język OLED (dni i pogoda)", "OLED-Sprache (Tage & Wetter)", "Idioma del OLED (días y tiempo)", "Langue de l'OLED (jours et météo)", "Lingua OLED (giorni e meteo)", "Idioma do OLED (dias e clima)", "OLED dili (günler ve hava)", "OLED-taal (dagen & weer)"),
    "Run on Start": ("Uruchamiaj przy starcie", "Beim Start ausführen", "Ejecutar al iniciar", "Lancer au démarrage", "Avvia all'accesso", "Executar ao iniciar", "Başlangıçta çalıştır", "Uitvoeren bij opstarten"),
    "✨ Software Update": ("✨ Aktualizacja", "✨ Software-Update", "✨ Actualización", "✨ Mise à jour", "✨ Aggiornamento", "✨ Atualização", "✨ Yazılım güncellemesi", "✨ Software-update"),
    "Check for Updates": ("Sprawdź aktualizacje", "Nach Updates suchen", "Buscar actualizaciones", "Rechercher des mises à jour", "Cerca aggiornamenti", "Verificar atualizações", "Güncellemeleri denetle", "Controleren op updates"),
    "Update to v{version}": ("Aktualizuj do v{version}", "Auf v{version} aktualisieren", "Actualizar a v{version}", "Mettre à jour vers v{version}", "Aggiorna a v{version}", "Atualizar para v{version}", "v{version} sürümüne güncelle", "Bijwerken naar v{version}"),
    "Up to Date": ("Aktualna wersja", "Aktuell", "Actualizado", "À jour", "Aggiornato", "Atualizado", "Güncel", "Up-to-date"),
    "Version: v{version}  •  Author: gizmous\nOriginal project: 0z-zy (based on Firewee)": (
        "Wersja: v{version}  •  Autor: gizmous\nOryginalny projekt: 0z-zy (na bazie Firewee)",
        "Version: v{version}  •  Autor: gizmous\nOriginalprojekt: 0z-zy (basierend auf Firewee)",
        "Versión: v{version}  •  Autor: gizmous\nProyecto original: 0z-zy (basado en Firewee)",
        "Version : v{version}  •  Auteur : gizmous\nProjet original : 0z-zy (basé sur Firewee)",
        "Versione: v{version}  •  Autore: gizmous\nProgetto originale: 0z-zy (basato su Firewee)",
        "Versão: v{version}  •  Autor: gizmous\nProjeto original: 0z-zy (baseado em Firewee)",
        "Sürüm: v{version}  •  Yazar: gizmous\nOrijinal proje: 0z-zy (Firewee tabanlı)",
        "Versie: v{version}  •  Auteur: gizmous\nOrigineel project: 0z-zy (gebaseerd op Firewee)",
    ),

    # --- Display ------------------------------------------------------------------
    "📺 Display Features": ("📺 Funkcje wyświetlacza", "📺 Anzeigefunktionen", "📺 Funciones de pantalla", "📺 Fonctions d'affichage", "📺 Funzioni del display", "📺 Recursos da tela", "📺 Ekran özellikleri", "📺 Weergavefuncties"),
    "Enable Clock": ("Włącz zegar", "Uhr aktivieren", "Activar reloj", "Activer l'horloge", "Attiva orologio", "Ativar relógio", "Saati etkinleştir", "Klok inschakelen"),
    "Enable Music Info": ("Włącz informacje o muzyce", "Musikinfo aktivieren", "Activar información de música", "Activer les infos musique", "Attiva info musica", "Ativar informações de música", "Müzik bilgisini etkinleştir", "Muziekinfo inschakelen"),
    "Player Style": ("Styl odtwarzacza", "Player-Stil", "Estilo del reproductor", "Style du lecteur", "Stile del lettore", "Estilo do player", "Oynatıcı stili", "Spelerstijl"),
    "Compact": ("Kompaktowy", "Kompakt", "Compacto", "Compact", "Compatto", "Compacto", "Kompakt", "Compact"),
    "Centered": ("Wyśrodkowany", "Zentriert", "Centrado", "Centré", "Centrato", "Centralizado", "Ortalanmış", "Gecentreerd"),
    "Ticker": ("Przewijany", "Laufschrift", "Desplazable", "Défilant", "Scorrevole", "Rolante", "Kayan yazı", "Lichtkrant"),
    "Minimal": ("Minimalny", "Minimal", "Mínimo", "Minimal", "Minimale", "Mínimo", "Minimal", "Minimaal"),
    "Always Show System Stats": ("Zawsze pokazuj statystyki systemu", "Systemstatistik immer anzeigen", "Mostrar siempre estadísticas del sistema", "Toujours afficher les stats système", "Mostra sempre le statistiche di sistema", "Sempre mostrar estatísticas do sistema", "Sistem istatistiklerini her zaman göster", "Systeemstatistieken altijd tonen"),
    "Auto-switch to System Stats in Games (only while gaming)": ("Statystyki systemu automatycznie w grach (tylko podczas gry)", "In Spielen automatisch zur Systemstatistik wechseln (nur beim Spielen)", "Cambiar a estadísticas en juegos (solo al jugar)", "Basculer sur les stats en jeu (uniquement en jeu)", "Passa alle statistiche nei giochi (solo durante il gioco)", "Mudar para estatísticas nos jogos (só durante o jogo)", "Oyunlarda sistem istatistiklerine geç (yalnızca oyun sırasında)", "In games automatisch naar systeemstatistieken (alleen tijdens het spelen)"),
    "ℹ Clock and \"Always Show System Stats\" can both be on only with Auto-switch enabled: System Stats appear while gaming and the clock outside games. Without Auto-switch, System Stats are shown all the time, so the clock is turned off.": (
        "ℹ Zegar i „Zawsze pokazuj statystyki systemu” mogą być włączone razem tylko z automatycznym przełączaniem: statystyki pojawiają się w grach, a zegar poza nimi. Bez automatycznego przełączania statystyki są widoczne cały czas, więc zegar zostaje wyłączony.",
        "ℹ Uhr und „Systemstatistik immer anzeigen“ können nur zusammen aktiv sein, wenn der automatische Wechsel an ist: Die Statistik erscheint in Spielen, die Uhr außerhalb. Ohne automatischen Wechsel wird die Statistik ständig angezeigt, daher wird die Uhr ausgeschaltet.",
        "ℹ El reloj y «Mostrar siempre estadísticas del sistema» solo pueden estar activos a la vez con el cambio automático: las estadísticas aparecen al jugar y el reloj fuera de los juegos. Sin el cambio automático, las estadísticas se muestran siempre, así que el reloj se desactiva.",
        "ℹ L'horloge et « Toujours afficher les stats système » ne peuvent être actives ensemble qu'avec la bascule automatique : les stats s'affichent en jeu et l'horloge en dehors. Sans bascule automatique, les stats sont affichées en permanence, donc l'horloge est désactivée.",
        "ℹ L'orologio e «Mostra sempre le statistiche di sistema» possono essere attivi insieme solo con il passaggio automatico: le statistiche compaiono durante il gioco e l'orologio fuori dai giochi. Senza passaggio automatico le statistiche restano sempre visibili, quindi l'orologio viene disattivato.",
        "ℹ O relógio e \"Sempre mostrar estatísticas do sistema\" só podem ficar ativos juntos com a troca automática: as estatísticas aparecem durante os jogos e o relógio fora deles. Sem a troca automática, as estatísticas ficam sempre visíveis, então o relógio é desativado.",
        "ℹ Saat ve \"Sistem istatistiklerini her zaman göster\" yalnızca otomatik geçiş açıkken birlikte açık olabilir: istatistikler oyunda, saat oyun dışında görünür. Otomatik geçiş olmadan istatistikler sürekli gösterilir, bu yüzden saat kapatılır.",
        "ℹ De klok en \"Systeemstatistieken altijd tonen\" kunnen alleen samen aan staan met automatisch wisselen: de statistieken verschijnen tijdens het gamen en de klok daarbuiten. Zonder automatisch wisselen worden de statistieken altijd getoond, dus gaat de klok uit.",
    ),
    "Show Game FPS (requires Administrator)": ("Pokazuj FPS w grze (wymaga administratora)", "Spiel-FPS anzeigen (erfordert Administrator)", "Mostrar FPS del juego (requiere administrador)", "Afficher les FPS en jeu (administrateur requis)", "Mostra gli FPS di gioco (richiede amministratore)", "Mostrar FPS do jogo (requer administrador)", "Oyun FPS'sini göster (yönetici gerekir)", "Game-FPS tonen (vereist beheerder)"),
    "✓ Running as Administrator — live game FPS is available.": ("✓ Uruchomiono jako administrator — FPS w grze jest dostępny.", "✓ Läuft als Administrator — Live-FPS in Spielen sind verfügbar.", "✓ Ejecutándose como administrador: los FPS del juego están disponibles.", "✓ Exécuté en administrateur — les FPS en jeu sont disponibles.", "✓ In esecuzione come amministratore: gli FPS di gioco sono disponibili.", "✓ Executando como administrador — o FPS do jogo está disponível.", "✓ Yönetici olarak çalışıyor — oyun FPS'si kullanılabilir.", "✓ Draait als beheerder — live game-FPS is beschikbaar."),
    "⚠ Not running as Administrator — the OLED FPS slot shows \"Admin\" instead of FPS. Run SteelSeries-OLED-Hub.exe as administrator (with \"Run on Start\" enabled, the hub starts elevated at every logon).": (
        "⚠ Program nie działa jako administrator — w miejscu FPS na OLED widać „Admin”. Uruchom SteelSeries-OLED-Hub.exe jako administrator (z włączonym „Uruchamiaj przy starcie” hub startuje z uprawnieniami przy każdym logowaniu).",
        "⚠ Läuft nicht als Administrator — das FPS-Feld auf dem OLED zeigt „Admin“ statt FPS. Starte SteelSeries-OLED-Hub.exe als Administrator (mit „Beim Start ausführen“ startet der Hub bei jeder Anmeldung mit erhöhten Rechten).",
        "⚠ No se ejecuta como administrador: el OLED muestra «Admin» en lugar de los FPS. Ejecuta SteelSeries-OLED-Hub.exe como administrador (con «Ejecutar al iniciar» activado, el hub se inicia con privilegios en cada inicio de sesión).",
        "⚠ Pas exécuté en administrateur — l'OLED affiche « Admin » au lieu des FPS. Lancez SteelSeries-OLED-Hub.exe en administrateur (avec « Lancer au démarrage », le hub démarre avec les droits élevés à chaque ouverture de session).",
        "⚠ Non in esecuzione come amministratore: sull'OLED appare «Admin» al posto degli FPS. Avvia SteelSeries-OLED-Hub.exe come amministratore (con «Avvia all'accesso» attivo, l'hub parte con privilegi elevati a ogni accesso).",
        "⚠ Não está executando como administrador — o OLED mostra \"Admin\" em vez do FPS. Execute o SteelSeries-OLED-Hub.exe como administrador (com \"Executar ao iniciar\" ativado, o hub inicia com privilégios a cada logon).",
        "⚠ Yönetici olarak çalışmıyor — OLED'de FPS yerine \"Admin\" görünür. SteelSeries-OLED-Hub.exe'yi yönetici olarak çalıştırın (\"Başlangıçta çalıştır\" açıkken hub her oturum açılışında yönetici haklarıyla başlar).",
        "⚠ Draait niet als beheerder — het OLED toont \"Admin\" in plaats van FPS. Start SteelSeries-OLED-Hub.exe als beheerder (met \"Uitvoeren bij opstarten\" start de hub bij elke aanmelding met verhoogde rechten).",
    ),
    "Show Headset Battery on Clock (needs HID Sync)": ("Bateria słuchawek na zegarze (wymaga HID Sync)", "Headset-Akku auf der Uhr (erfordert HID-Sync)", "Batería de los auriculares en el reloj (requiere HID Sync)", "Batterie du casque sur l'horloge (HID Sync requis)", "Batteria delle cuffie sull'orologio (richiede HID Sync)", "Bateria do headset no relógio (requer HID Sync)", "Saatte kulaklık pili (HID Sync gerekir)", "Headsetbatterij op de klok (vereist HID-sync)"),
    "Show Battery Percentage Number": ("Pokazuj procent baterii", "Akkustand in Prozent anzeigen", "Mostrar porcentaje de batería", "Afficher le pourcentage de batterie", "Mostra la percentuale della batteria", "Mostrar porcentagem da bateria", "Pil yüzdesini göster", "Batterijpercentage tonen"),
    "Warn on OLED when Battery Is Low (15% / 5%)": ("Ostrzegaj na OLED o słabej baterii (15% / 5%)", "Bei niedrigem Akku auf dem OLED warnen (15 % / 5 %)", "Avisar en el OLED con batería baja (15 % / 5 %)", "Avertir sur l'OLED si la batterie est faible (15 % / 5 %)", "Avvisa sull'OLED con batteria scarica (15% / 5%)", "Avisar no OLED com bateria fraca (15% / 5%)", "Pil azaldığında OLED'de uyar (%15 / %5)", "Waarschuwen op het OLED bij lage batterij (15% / 5%)"),
    "🔋 Test Low Battery Warning": ("🔋 Testuj ostrzeżenie o baterii", "🔋 Akkuwarnung testen", "🔋 Probar aviso de batería baja", "🔋 Tester l'alerte de batterie faible", "🔋 Prova l'avviso di batteria scarica", "🔋 Testar aviso de bateria fraca", "🔋 Düşük pil uyarısını test et", "🔋 Batterijwaarschuwing testen"),
    "Selected GPU": ("Wybrana karta graficzna", "Ausgewählte GPU", "GPU seleccionada", "GPU sélectionné", "GPU selezionata", "GPU selecionada", "Seçili GPU", "Geselecteerde GPU"),
    "HW Polling Rate": ("Częstotliwość odczytu sprzętu", "Hardware-Abfragerate", "Frecuencia de lectura del hardware", "Fréquence de lecture matérielle", "Frequenza di lettura hardware", "Taxa de leitura do hardware", "Donanım okuma sıklığı", "Hardware-uitleesfrequentie"),
    "1s (Default)": ("1s (domyślnie)", "1s (Standard)", "1s (predeterminado)", "1s (par défaut)", "1s (predefinito)", "1s (padrão)", "1s (varsayılan)", "1s (standaard)"),
    "2s (Default)": ("2s (domyślnie)", "2s (Standard)", "2s (predeterminado)", "2s (par défaut)", "2s (predefinito)", "2s (padrão)", "2s (varsayılan)", "2s (standaard)"),
    "1s (Fast)": ("1s (szybko)", "1s (schnell)", "1s (rápido)", "1s (rapide)", "1s (veloce)", "1s (rápido)", "1s (hızlı)", "1s (snel)"),
    "🌦️ Weather & Clock Left Widget": ("🌦️ Pogoda i lewy widżet zegara", "🌦️ Wetter & linkes Uhr-Widget", "🌦️ Tiempo y widget izquierdo del reloj", "🌦️ Météo et widget gauche de l'horloge", "🌦️ Meteo e widget sinistro dell'orologio", "🌦️ Clima e widget esquerdo do relógio", "🌦️ Hava durumu ve saatin sol bileşeni", "🌦️ Weer & linkerwidget van de klok"),
    "Enable Weather (Mini-icon on Clock)": ("Włącz pogodę (mała ikona na zegarze)", "Wetter aktivieren (Mini-Symbol auf der Uhr)", "Activar el tiempo (miniicono en el reloj)", "Activer la météo (mini-icône sur l'horloge)", "Attiva meteo (mini icona sull'orologio)", "Ativar clima (mini-ícone no relógio)", "Hava durumunu etkinleştir (saatte mini simge)", "Weer inschakelen (mini-icoon op de klok)"),
    "Show Mute / Deafen Icons on Clock (Replaces Weather Cloud)": ("Ikony wyciszenia na zegarze (zamiast chmurki pogody)", "Stumm-/Taub-Symbole auf der Uhr (ersetzt die Wetterwolke)", "Iconos de silencio en el reloj (sustituyen la nube del tiempo)", "Icônes muet/sourdine sur l'horloge (remplacent le nuage météo)", "Icone muto/silenzio sull'orologio (al posto della nuvola meteo)", "Ícones de mudo no relógio (substituem a nuvem do clima)", "Saatte sessiz/sağır simgeleri (hava bulutunun yerine)", "Dempicoontjes op de klok (vervangen de weerwolk)"),
    "City Name": ("Miasto", "Stadt", "Ciudad", "Ville", "Città", "Cidade", "Şehir", "Stad"),
    "AQI Region / Standard": ("Region / norma AQI", "AQI-Region / -Standard", "Región / estándar AQI", "Région / norme AQI", "Regione / standard AQI", "Região / padrão AQI", "AQI bölgesi / standardı", "AQI-regio / -norm"),
    "Auto (By City)": ("Automatycznie (wg miasta)", "Automatisch (nach Stadt)", "Automático (según la ciudad)", "Automatique (selon la ville)", "Automatico (in base alla città)", "Automático (pela cidade)", "Otomatik (şehre göre)", "Automatisch (op basis van stad)"),
    "Europe (EU - CAQI)": ("Europa (EU - CAQI)", "Europa (EU - CAQI)", "Europa (EU - CAQI)", "Europe (EU - CAQI)", "Europa (EU - CAQI)", "Europa (EU - CAQI)", "Avrupa (EU - CAQI)", "Europa (EU - CAQI)"),
    "USA / Americas (US - EPA)": ("USA / Ameryka (US - EPA)", "USA / Amerika (US - EPA)", "EE. UU. / América (US - EPA)", "États-Unis / Amériques (US - EPA)", "USA / Americhe (US - EPA)", "EUA / Américas (US - EPA)", "ABD / Amerika (US - EPA)", "VS / Amerika (US - EPA)"),
    "Poland (PL - GIOS)": ("Polska (PL - GIOŚ)", "Polen (PL - GIOS)", "Polonia (PL - GIOS)", "Pologne (PL - GIOS)", "Polonia (PL - GIOS)", "Polônia (PL - GIOS)", "Polonya (PL - GIOS)", "Polen (PL - GIOS)"),
    "United Kingdom (UK - DAQI)": ("Wielka Brytania (UK - DAQI)", "Vereinigtes Königreich (UK - DAQI)", "Reino Unido (UK - DAQI)", "Royaume-Uni (UK - DAQI)", "Regno Unito (UK - DAQI)", "Reino Unido (UK - DAQI)", "Birleşik Krallık (UK - DAQI)", "Verenigd Koninkrijk (UK - DAQI)"),
    "China (CN - MEP)": ("Chiny (CN - MEP)", "China (CN - MEP)", "China (CN - MEP)", "Chine (CN - MEP)", "Cina (CN - MEP)", "China (CN - MEP)", "Çin (CN - MEP)", "China (CN - MEP)"),
    "India (IN - NAQI)": ("Indie (IN - NAQI)", "Indien (IN - NAQI)", "India (IN - NAQI)", "Inde (IN - NAQI)", "India (IN - NAQI)", "Índia (IN - NAQI)", "Hindistan (IN - NAQI)", "India (IN - NAQI)"),
    "Canada (CA - AQHI)": ("Kanada (CA - AQHI)", "Kanada (CA - AQHI)", "Canadá (CA - AQHI)", "Canada (CA - AQHI)", "Canada (CA - AQHI)", "Canadá (CA - AQHI)", "Kanada (CA - AQHI)", "Canada (CA - AQHI)"),
    "Australia (AU - NEPM)": ("Australia (AU - NEPM)", "Australien (AU - NEPM)", "Australia (AU - NEPM)", "Australie (AU - NEPM)", "Australia (AU - NEPM)", "Austrália (AU - NEPM)", "Avustralya (AU - NEPM)", "Australië (AU - NEPM)"),
    "Hotkey Display Time (s)": ("Czas wyświetlania po skrócie (s)", "Anzeigedauer per Tastenkürzel (s)", "Tiempo en pantalla con atajo (s)", "Durée d'affichage par raccourci (s)", "Durata con scorciatoia (s)", "Tempo de exibição pelo atalho (s)", "Kısayolla gösterim süresi (sn)", "Weergaveduur via sneltoets (s)"),
    "🎯 Profile Switch Overlay": ("🎯 Komunikat o zmianie profilu", "🎯 Einblendung beim Profilwechsel", "🎯 Aviso de cambio de perfil", "🎯 Notification de changement de profil", "🎯 Avviso di cambio profilo", "🎯 Aviso de troca de perfil", "🎯 Profil değişimi bildirimi", "🎯 Melding bij profielwissel"),
    "Show Profile Name on OLED when Changed": ("Pokazuj nazwę profilu na OLED po zmianie", "Profilnamen beim Wechsel auf dem OLED zeigen", "Mostrar el nombre del perfil en el OLED al cambiar", "Afficher le nom du profil sur l'OLED au changement", "Mostra il nome del profilo sull'OLED al cambio", "Mostrar o nome do perfil no OLED ao trocar", "Değişince profil adını OLED'de göster", "Profielnaam op het OLED tonen bij wissel"),
    "Overlay Display Time (s)": ("Czas wyświetlania komunikatu (s)", "Anzeigedauer der Einblendung (s)", "Duración del aviso (s)", "Durée de la notification (s)", "Durata dell'avviso (s)", "Duração do aviso (s)", "Bildirim süresi (sn)", "Duur van de melding (s)"),
    "🎯 Test Profile Overlay Now": ("🎯 Testuj komunikat profilu", "🎯 Profileinblendung testen", "🎯 Probar aviso de perfil", "🎯 Tester la notification de profil", "🎯 Prova l'avviso del profilo", "🎯 Testar aviso de perfil", "🎯 Profil bildirimini test et", "🎯 Profielmelding testen"),
    "🖥️ Per-Profile OLED View": ("🖥️ Widok OLED dla profilu", "🖥️ OLED-Ansicht pro Profil", "🖥️ Vista del OLED por perfil", "🖥️ Vue OLED par profil", "🖥️ Vista OLED per profilo", "🖥️ Visualização do OLED por perfil", "🖥️ Profil başına OLED görünümü", "🖥️ OLED-weergave per profiel"),
    "Choose what the OLED shows while a SteelSeries GG profile is active. Default keeps the rules above; volume, profile, lock-key and battery notices still appear on top.": (
        "Wybierz, co pokazuje OLED, gdy aktywny jest dany profil SteelSeries GG. „Domyślny” zachowuje powyższe reguły; komunikaty głośności, profilu, Caps Lock i baterii nadal pojawiają się na wierzchu.",
        "Wähle, was das OLED zeigt, während ein SteelSeries-GG-Profil aktiv ist. „Standard“ behält die obigen Regeln; Lautstärke-, Profil-, Feststell- und Akkumeldungen erscheinen weiterhin darüber.",
        "Elige qué muestra el OLED mientras un perfil de SteelSeries GG está activo. «Predeterminado» mantiene las reglas de arriba; los avisos de volumen, perfil, teclas de bloqueo y batería siguen apareciendo encima.",
        "Choisissez ce que l'OLED affiche lorsqu'un profil SteelSeries GG est actif. « Par défaut » garde les règles ci-dessus ; les notifications de volume, de profil, de verrouillage et de batterie restent affichées par-dessus.",
        "Scegli cosa mostra l'OLED mentre è attivo un profilo di SteelSeries GG. «Predefinito» mantiene le regole sopra; gli avvisi di volume, profilo, tasti di blocco e batteria compaiono comunque sopra.",
        "Escolha o que o OLED mostra enquanto um perfil do SteelSeries GG está ativo. \"Padrão\" mantém as regras acima; os avisos de volume, perfil, teclas de bloqueio e bateria continuam aparecendo por cima.",
        "Bir SteelSeries GG profili etkinken OLED'in ne göstereceğini seçin. \"Varsayılan\" yukarıdaki kuralları korur; ses, profil, kilit tuşu ve pil bildirimleri yine üstte görünür.",
        "Kies wat het OLED toont terwijl een SteelSeries GG-profiel actief is. \"Standaard\" houdt de regels hierboven aan; meldingen voor volume, profiel, vergrendeltoetsen en batterij verschijnen nog steeds bovenop.",
    ),
    "Default": ("Domyślny", "Standard", "Predeterminado", "Par défaut", "Predefinito", "Padrão", "Varsayılan", "Standaard"),
    "Clock": ("Zegar", "Uhr", "Reloj", "Horloge", "Orologio", "Relógio", "Saat", "Klok"),
    "System Stats": ("Statystyki systemu", "Systemstatistik", "Estadísticas del sistema", "Stats système", "Statistiche di sistema", "Estatísticas do sistema", "Sistem istatistikleri", "Systeemstatistieken"),
    "Music Player": ("Odtwarzacz muzyki", "Musikplayer", "Reproductor de música", "Lecteur de musique", "Lettore musicale", "Player de música", "Müzik çalar", "Muziekspeler"),
    "Weather": ("Pogoda", "Wetter", "Tiempo", "Météo", "Meteo", "Clima", "Hava durumu", "Weer"),
    "Empty": ("Pusty", "Leer", "Vacío", "Vide", "Vuoto", "Vazio", "Boş", "Leeg"),
    "🔄 Refresh from GG": ("🔄 Odśwież z GG", "🔄 Aus GG aktualisieren", "🔄 Actualizar desde GG", "🔄 Actualiser depuis GG", "🔄 Aggiorna da GG", "🔄 Atualizar do GG", "🔄 GG'den yenile", "🔄 Vernieuwen uit GG"),
    "Loading profiles from SteelSeries GG…": ("Wczytywanie profili z SteelSeries GG…", "Profile werden aus SteelSeries GG geladen…", "Cargando perfiles de SteelSeries GG…", "Chargement des profils depuis SteelSeries GG…", "Caricamento dei profili da SteelSeries GG…", "Carregando perfis do SteelSeries GG…", "SteelSeries GG'den profiller yükleniyor…", "Profielen laden uit SteelSeries GG…"),
    "Found {count} profiles in SteelSeries GG.": ("Znaleziono profile w SteelSeries GG: {count}.", "{count} Profile in SteelSeries GG gefunden.", "Se encontraron {count} perfiles en SteelSeries GG.", "{count} profils trouvés dans SteelSeries GG.", "Trovati {count} profili in SteelSeries GG.", "{count} perfis encontrados no SteelSeries GG.", "SteelSeries GG'de {count} profil bulundu.", "{count} profielen gevonden in SteelSeries GG."),
    "SteelSeries GG is not reachable — showing saved profiles only.": ("SteelSeries GG nie odpowiada — widać tylko zapisane profile.", "SteelSeries GG ist nicht erreichbar — nur gespeicherte Profile werden angezeigt.", "SteelSeries GG no responde: solo se muestran los perfiles guardados.", "SteelSeries GG est injoignable — seuls les profils enregistrés sont affichés.", "SteelSeries GG non è raggiungibile: vengono mostrati solo i profili salvati.", "O SteelSeries GG não está acessível — mostrando apenas perfis salvos.", "SteelSeries GG'ye ulaşılamıyor — yalnızca kayıtlı profiller gösteriliyor.", "SteelSeries GG is niet bereikbaar — alleen opgeslagen profielen worden getoond."),
    "No profiles yet — start SteelSeries GG and press Refresh.": ("Brak profili — uruchom SteelSeries GG i kliknij Odśwież.", "Noch keine Profile — starte SteelSeries GG und klicke auf Aktualisieren.", "Aún no hay perfiles: inicia SteelSeries GG y pulsa Actualizar.", "Aucun profil pour l'instant — lancez SteelSeries GG et cliquez sur Actualiser.", "Ancora nessun profilo: avvia SteelSeries GG e premi Aggiorna.", "Nenhum perfil ainda — inicie o SteelSeries GG e clique em Atualizar.", "Henüz profil yok — SteelSeries GG'yi başlatıp Yenile'ye basın.", "Nog geen profielen — start SteelSeries GG en klik op Vernieuwen."),
    "No profiles yet — start SteelSeries GG and press Refresh, or add a profile by name.": ("Brak profili — uruchom SteelSeries GG i kliknij Odśwież albo dodaj profil po nazwie.", "Noch keine Profile — starte SteelSeries GG und klicke auf Aktualisieren oder füge ein Profil per Namen hinzu.", "Aún no hay perfiles: inicia SteelSeries GG y pulsa Actualizar, o añade un perfil por nombre.", "Aucun profil pour l'instant — lancez SteelSeries GG et cliquez sur Actualiser, ou ajoutez un profil par son nom.", "Ancora nessun profilo: avvia SteelSeries GG e premi Aggiorna, oppure aggiungi un profilo per nome.", "Nenhum perfil ainda — inicie o SteelSeries GG e clique em Atualizar, ou adicione um perfil pelo nome.", "Henüz profil yok — SteelSeries GG'yi başlatıp Yenile'ye basın veya adıyla bir profil ekleyin.", "Nog geen profielen — start SteelSeries GG en klik op Vernieuwen, of voeg een profiel toe op naam."),
    "active": ("aktywny", "aktiv", "activo", "actif", "attivo", "ativo", "etkin", "actief"),
    "not in GG": ("brak w GG", "nicht in GG", "no está en GG", "absent de GG", "non in GG", "não está no GG", "GG'de yok", "niet in GG"),
    "⌨️ Keyboard Lock Keys Indicators": ("⌨️ Wskaźniki Caps / Num / Scroll Lock", "⌨️ Anzeige der Feststelltasten", "⌨️ Indicadores de teclas de bloqueo", "⌨️ Indicateurs des touches de verrouillage", "⌨️ Indicatori dei tasti di blocco", "⌨️ Indicadores das teclas de bloqueio", "⌨️ Kilit tuşu göstergeleri", "⌨️ Indicatoren voor vergrendeltoetsen"),
    "Show Caps / Num / Scroll Lock Overlay": ("Komunikat Caps / Num / Scroll Lock", "Caps-/Num-/Scroll-Lock-Einblendung anzeigen", "Mostrar aviso de Bloq Mayús / Num / Despl", "Afficher la notification Verr. Maj / Num / Défil", "Mostra avviso Bloc Maiusc / Num / Scorr", "Mostrar aviso de Caps / Num / Scroll Lock", "Caps / Num / Scroll Lock bildirimini göster", "Melding voor Caps / Num / Scroll Lock tonen"),
    "Lock Overlay Duration (s)": ("Czas komunikatu blokad (s)", "Dauer der Feststell-Einblendung (s)", "Duración del aviso de bloqueo (s)", "Durée de la notification de verrouillage (s)", "Durata dell'avviso di blocco (s)", "Duração do aviso de bloqueio (s)", "Kilit bildirimi süresi (sn)", "Duur van de vergrendelmelding (s)"),
    "Show Lock Badges on Clock ([C] [N] [S])": ("Znaczniki blokad na zegarze ([C] [N] [S])", "Feststell-Badges auf der Uhr ([C] [N] [S])", "Indicadores en el reloj ([C] [N] [S])", "Badges de verrouillage sur l'horloge ([C] [N] [S])", "Badge dei blocchi sull'orologio ([C] [N] [S])", "Indicadores no relógio ([C] [N] [S])", "Saatte kilit rozetleri ([C] [N] [S])", "Vergrendelbadges op de klok ([C] [N] [S])"),
    "⌨️ Test Lock Keys Overlay Now": ("⌨️ Testuj komunikat blokad", "⌨️ Feststell-Einblendung testen", "⌨️ Probar aviso de teclas de bloqueo", "⌨️ Tester la notification de verrouillage", "⌨️ Prova l'avviso dei tasti di blocco", "⌨️ Testar aviso das teclas de bloqueio", "⌨️ Kilit tuşu bildirimini test et", "⌨️ Vergrendelmelding testen"),

    # --- Lighting -----------------------------------------------------------------
    "💡 Lighting Colours": ("💡 Kolory podświetlenia", "💡 Beleuchtungsfarben", "💡 Colores de iluminación", "💡 Couleurs d'éclairage", "💡 Colori dell'illuminazione", "💡 Cores da iluminação", "💡 Aydınlatma renkleri", "💡 Verlichtingskleuren"),
    "By default your keyboard and mouse keep the lighting of your SteelSeries GG profile. A colour set here is applied by the hub instead (through GameSense). The AFK blackout always takes priority.": (
        "Domyślnie klawiatura i mysz mają podświetlenie z profilu SteelSeries GG. Kolor ustawiony tutaj hub nakłada zamiast niego (przez GameSense). Wygaszenie w trybie AFK zawsze ma pierwszeństwo.",
        "Standardmäßig behalten Tastatur und Maus die Beleuchtung deines SteelSeries-GG-Profils. Eine hier gewählte Farbe setzt der Hub stattdessen (über GameSense). Die AFK-Abschaltung hat immer Vorrang.",
        "Por defecto, el teclado y el ratón mantienen la iluminación de tu perfil de SteelSeries GG. Un color elegido aquí lo aplica el hub en su lugar (mediante GameSense). El apagado AFK siempre tiene prioridad.",
        "Par défaut, le clavier et la souris gardent l'éclairage de votre profil SteelSeries GG. Une couleur choisie ici est appliquée par le hub à la place (via GameSense). L'extinction AFK reste toujours prioritaire.",
        "Di norma tastiera e mouse mantengono l'illuminazione del profilo di SteelSeries GG. Un colore scelto qui viene applicato dall'hub al suo posto (tramite GameSense). Lo spegnimento AFK ha sempre la priorità.",
        "Por padrão, o teclado e o mouse mantêm a iluminação do seu perfil do SteelSeries GG. Uma cor definida aqui é aplicada pelo hub no lugar dela (via GameSense). O apagamento AFK sempre tem prioridade.",
        "Varsayılan olarak klavye ve fare SteelSeries GG profilinizin aydınlatmasını korur. Burada seçilen rengi hub onun yerine uygular (GameSense üzerinden). AFK karartması her zaman önceliklidir.",
        "Standaard houden toetsenbord en muis de verlichting van je SteelSeries GG-profiel. Een kleur die je hier kiest, past de hub in plaats daarvan toe (via GameSense). Het uitschakelen bij AFK heeft altijd voorrang.",
    ),
    "🌈 Default Colour": ("🌈 Kolor domyślny", "🌈 Standardfarbe", "🌈 Color predeterminado", "🌈 Couleur par défaut", "🌈 Colore predefinito", "🌈 Cor padrão", "🌈 Varsayılan renk", "🌈 Standaardkleur"),
    "Use a Custom Colour instead of GG Lighting": ("Własny kolor zamiast podświetlenia GG", "Eigene Farbe statt GG-Beleuchtung", "Color propio en lugar de la iluminación de GG", "Couleur personnalisée au lieu de l'éclairage GG", "Colore personalizzato al posto dell'illuminazione GG", "Cor personalizada em vez da iluminação do GG", "GG aydınlatması yerine özel renk", "Eigen kleur in plaats van GG-verlichting"),
    "Colour": ("Kolor", "Farbe", "Color", "Couleur", "Colore", "Cor", "Renk", "Kleur"),
    "Default Lighting Colour": ("Domyślny kolor podświetlenia", "Standard-Beleuchtungsfarbe", "Color de iluminación predeterminado", "Couleur d'éclairage par défaut", "Colore di illuminazione predefinito", "Cor de iluminação padrão", "Varsayılan aydınlatma rengi", "Standaard verlichtingskleur"),
    "Colour for '{name}'": ("Kolor dla „{name}”", "Farbe für „{name}“", "Color para «{name}»", "Couleur pour « {name} »", "Colore per «{name}»", "Cor para \"{name}\"", "\"{name}\" için renk", "Kleur voor '{name}'"),
    "🎨 Per-Profile Colours": ("🎨 Kolory dla profili", "🎨 Farben pro Profil", "🎨 Colores por perfil", "🎨 Couleurs par profil", "🎨 Colori per profilo", "🎨 Cores por perfil", "🎨 Profil başına renkler", "🎨 Kleuren per profiel"),
    "Enable Per-Profile Colours": ("Włącz kolory dla profili", "Farben pro Profil aktivieren", "Activar colores por perfil", "Activer les couleurs par profil", "Attiva i colori per profilo", "Ativar cores por perfil", "Profil başına renkleri etkinleştir", "Kleuren per profiel inschakelen"),
    "Each SteelSeries GG profile can have its own colour, applied when GG switches to it. Default uses the colour above (or GG's own lighting when it is off); Lights Off turns the backlight off for that profile.": (
        "Każdy profil SteelSeries GG może mieć własny kolor, nakładany po przełączeniu na niego. „Domyślny” używa koloru powyżej (albo podświetlenia GG, gdy jest wyłączony); „Wyłączone” gasi podświetlenie w tym profilu.",
        "Jedes SteelSeries-GG-Profil kann eine eigene Farbe haben, die beim Wechsel angewendet wird. „Standard“ nutzt die Farbe oben (oder die GG-Beleuchtung, wenn sie aus ist); „Licht aus“ schaltet die Beleuchtung für dieses Profil ab.",
        "Cada perfil de SteelSeries GG puede tener su propio color, aplicado al cambiar a él. «Predeterminado» usa el color de arriba (o la iluminación de GG si está desactivado); «Luces apagadas» apaga la retroiluminación en ese perfil.",
        "Chaque profil SteelSeries GG peut avoir sa propre couleur, appliquée quand GG bascule dessus. « Par défaut » utilise la couleur ci-dessus (ou l'éclairage de GG si elle est désactivée) ; « Lumières éteintes » éteint le rétroéclairage pour ce profil.",
        "Ogni profilo di SteelSeries GG può avere un proprio colore, applicato quando GG passa a quel profilo. «Predefinito» usa il colore sopra (o l'illuminazione di GG se è disattivato); «Luci spente» spegne la retroilluminazione per quel profilo.",
        "Cada perfil do SteelSeries GG pode ter sua própria cor, aplicada quando o GG muda para ele. \"Padrão\" usa a cor acima (ou a iluminação do GG quando ela está desligada); \"Luzes apagadas\" desliga a iluminação nesse perfil.",
        "Her SteelSeries GG profilinin, ona geçildiğinde uygulanan kendi rengi olabilir. \"Varsayılan\" yukarıdaki rengi (kapalıysa GG'nin kendi aydınlatmasını) kullanır; \"Işıklar kapalı\" bu profilde arka ışığı kapatır.",
        "Elk SteelSeries GG-profiel kan een eigen kleur hebben, die wordt toegepast als GG ernaar wisselt. \"Standaard\" gebruikt de kleur hierboven (of de eigen GG-verlichting als die uit staat); \"Licht uit\" schakelt de verlichting voor dat profiel uit.",
    ),
    "Custom Colour": ("Własny kolor", "Eigene Farbe", "Color propio", "Couleur choisie", "Colore su misura", "Cor personalizada", "Özel renk", "Eigen kleur"),
    "Lights Off": ("Wyłączone", "Licht aus", "Luces apagadas", "Lumières éteintes", "Luci spente", "Luzes apagadas", "Işıklar kapalı", "Licht uit"),
    "OFF": ("WYŁ.", "AUS", "APAG.", "ÉTEINT", "SPENTO", "DESL.", "KAPALI", "UIT"),
    "➕ Add Profile by Name": ("➕ Dodaj profil po nazwie", "➕ Profil per Namen hinzufügen", "➕ Añadir perfil por nombre", "➕ Ajouter un profil par nom", "➕ Aggiungi profilo per nome", "➕ Adicionar perfil pelo nome", "➕ Adıyla profil ekle", "➕ Profiel toevoegen op naam"),

    # --- AFK ----------------------------------------------------------------------
    "💤 Idle / AFK Mode": ("💤 Tryb bezczynności / AFK", "💤 Leerlauf / AFK-Modus", "💤 Inactividad / modo AFK", "💤 Inactivité / mode AFK", "💤 Inattività / modalità AFK", "💤 Inatividade / modo AFK", "💤 Boşta / AFK modu", "💤 Inactief / AFK-modus"),
    "Enable OLED, Keyboard & Mouse Dimming on Idle": ("Wygaszaj OLED, klawiaturę i mysz przy bezczynności", "OLED, Tastatur & Maus bei Inaktivität abdunkeln", "Apagar OLED, teclado y ratón por inactividad", "Éteindre OLED, clavier et souris en cas d'inactivité", "Spegni OLED, tastiera e mouse in caso di inattività", "Apagar OLED, teclado e mouse por inatividade", "Boştayken OLED, klavye ve fareyi karart", "OLED, toetsenbord & muis dimmen bij inactiviteit"),
    "Disable Idle / AFK Mode During Games": ("Wyłącz tryb AFK podczas gier", "AFK-Modus in Spielen deaktivieren", "Desactivar el modo AFK durante los juegos", "Désactiver le mode AFK pendant les jeux", "Disattiva la modalità AFK durante i giochi", "Desativar o modo AFK durante jogos", "Oyunlar sırasında AFK modunu kapat", "AFK-modus uitschakelen tijdens games"),
    "Enter AFK Immediately when the PC Is Locked (Win+L)": ("Od razu AFK po zablokowaniu komputera (Win+L)", "Sofort AFK, wenn der PC gesperrt wird (Win+L)", "Entrar en AFK al bloquear el PC (Win+L)", "Passer en AFK dès le verrouillage du PC (Win+L)", "Vai in AFK subito al blocco del PC (Win+L)", "Entrar em AFK ao bloquear o PC (Win+L)", "Bilgisayar kilitlenince hemen AFK (Win+L)", "Direct AFK als de pc vergrendeld wordt (Win+L)"),
    "Turn Off Keyboard Lighting in AFK": ("Wyłączaj podświetlenie klawiatury w AFK", "Tastaturbeleuchtung bei AFK ausschalten", "Apagar la iluminación del teclado en AFK", "Éteindre l'éclairage du clavier en AFK", "Spegni l'illuminazione della tastiera in AFK", "Desligar a iluminação do teclado em AFK", "AFK'da klavye aydınlatmasını kapat", "Toetsenbordverlichting uit bij AFK"),
    "Turn Off Mouse & Other RGB Lighting in AFK": ("Wyłączaj podświetlenie myszy i innych RGB w AFK", "Maus- & sonstige RGB-Beleuchtung bei AFK ausschalten", "Apagar la iluminación del ratón y otros RGB en AFK", "Éteindre la souris et les autres RGB en AFK", "Spegni mouse e altri RGB in AFK", "Desligar mouse e outros RGB em AFK", "AFK'da fare ve diğer RGB aydınlatmayı kapat", "Muis- & overige RGB-verlichting uit bij AFK"),
    "Idle Timeout (minutes)": ("Czas bezczynności (minuty)", "Leerlaufzeit (Minuten)", "Tiempo de inactividad (minutos)", "Délai d'inactivité (minutes)", "Tempo di inattività (minuti)", "Tempo de inatividade (minutos)", "Boşta kalma süresi (dakika)", "Inactiviteitstijd (minuten)"),
    "🌙 Test AFK Mode Now (1.5s delay)": ("🌙 Testuj tryb AFK (po 1,5 s)", "🌙 AFK-Modus testen (nach 1,5 s)", "🌙 Probar el modo AFK (tras 1,5 s)", "🌙 Tester le mode AFK (après 1,5 s)", "🌙 Prova la modalità AFK (dopo 1,5 s)", "🌙 Testar o modo AFK (após 1,5 s)", "🌙 AFK modunu test et (1,5 sn sonra)", "🌙 AFK-modus testen (na 1,5 s)"),
    "Turns off the 128×40 OLED screen, keyboard RGB, and mouse RGB after the configured inactivity timeout, and automatically restores your active SteelSeries GG profile upon any mouse, keyboard, or controller activity.": (
        "Wyłącza ekran OLED 128×40 oraz podświetlenie RGB klawiatury i myszy po ustawionym czasie bezczynności, a przy dowolnym ruchu myszy, klawiatury lub kontrolera przywraca aktywny profil SteelSeries GG.",
        "Schaltet den 128×40-OLED-Bildschirm sowie die RGB-Beleuchtung von Tastatur und Maus nach der eingestellten Leerlaufzeit ab und stellt bei jeder Maus-, Tastatur- oder Controller-Aktivität dein aktives SteelSeries-GG-Profil wieder her.",
        "Apaga la pantalla OLED de 128×40 y la iluminación RGB del teclado y del ratón tras el tiempo de inactividad configurado, y restaura tu perfil activo de SteelSeries GG con cualquier actividad del ratón, el teclado o el mando.",
        "Éteint l'écran OLED 128×40 et l'éclairage RGB du clavier et de la souris après le délai d'inactivité choisi, puis restaure automatiquement votre profil SteelSeries GG actif dès la moindre activité de la souris, du clavier ou d'une manette.",
        "Spegne lo schermo OLED 128×40 e l'illuminazione RGB di tastiera e mouse dopo il tempo di inattività impostato, e ripristina automaticamente il profilo attivo di SteelSeries GG a qualsiasi attività di mouse, tastiera o controller.",
        "Desliga a tela OLED 128×40 e a iluminação RGB do teclado e do mouse após o tempo de inatividade configurado, e restaura automaticamente o seu perfil ativo do SteelSeries GG com qualquer atividade do mouse, teclado ou controle.",
        "Ayarlanan boşta kalma süresinden sonra 128×40 OLED ekranı ve klavye ile farenin RGB aydınlatmasını kapatır; fare, klavye veya oyun kumandasında herhangi bir hareket olduğunda etkin SteelSeries GG profilinizi otomatik olarak geri yükler.",
        "Schakelt het 128×40 OLED-scherm en de RGB-verlichting van toetsenbord en muis uit na de ingestelde inactiviteitstijd, en herstelt automatisch je actieve SteelSeries GG-profiel bij elke muis-, toetsenbord- of controlleractiviteit.",
    ),
    "🌙 Night Mode": ("🌙 Tryb nocny", "🌙 Nachtmodus", "🌙 Modo nocturno", "🌙 Mode nuit", "🌙 Modalità notte", "🌙 Modo noturno", "🌙 Gece modu", "🌙 Nachtmodus"),
    "Turn Keyboard & Mouse Lighting Off at Night": ("Wyłączaj podświetlenie klawiatury i myszy w nocy", "Tastatur- & Mausbeleuchtung nachts ausschalten", "Apagar la iluminación del teclado y ratón por la noche", "Éteindre l'éclairage du clavier et de la souris la nuit", "Spegni l'illuminazione di tastiera e mouse di notte", "Desligar a iluminação do teclado e mouse à noite", "Geceleri klavye ve fare aydınlatmasını kapat", "Toetsenbord- & muisverlichting 's nachts uit"),
    "From (HH:MM)": ("Od (GG:MM)", "Von (HH:MM)", "Desde (HH:MM)", "De (HH:MM)", "Dalle (HH:MM)", "Das (HH:MM)", "Başlangıç (SS:DD)", "Van (UU:MM)"),
    "Until (HH:MM)": ("Do (GG:MM)", "Bis (HH:MM)", "Hasta (HH:MM)", "À (HH:MM)", "Alle (HH:MM)", "Até (HH:MM)", "Bitiş (SS:DD)", "Tot (UU:MM)"),
    "The OLED keeps working; only the lighting goes dark during these hours.": ("OLED działa dalej; w tych godzinach gaśnie tylko podświetlenie.", "Das OLED läuft weiter; in diesen Stunden wird nur die Beleuchtung dunkel.", "El OLED sigue funcionando; en esas horas solo se apaga la iluminación.", "L'OLED continue de fonctionner ; seul l'éclairage s'éteint pendant ces heures.", "L'OLED continua a funzionare; in queste ore si spegne solo l'illuminazione.", "O OLED continua funcionando; nesse horário só a iluminação apaga.", "OLED çalışmaya devam eder; bu saatlerde yalnızca aydınlatma kararır.", "Het OLED blijft werken; alleen de verlichting gaat in deze uren uit."),

    # --- Multimedia ---------------------------------------------------------------
    "🎵 Spotify Configuration": ("🎵 Konfiguracja Spotify", "🎵 Spotify-Konfiguration", "🎵 Configuración de Spotify", "🎵 Configuration de Spotify", "🎵 Configurazione di Spotify", "🎵 Configuração do Spotify", "🎵 Spotify yapılandırması", "🎵 Spotify-configuratie"),
    "Enable Spotify Integration": ("Włącz integrację ze Spotify", "Spotify-Integration aktivieren", "Activar la integración con Spotify", "Activer l'intégration Spotify", "Attiva l'integrazione con Spotify", "Ativar integração com o Spotify", "Spotify entegrasyonunu etkinleştir", "Spotify-integratie inschakelen"),
    "Connection Port": ("Port połączenia", "Verbindungsport", "Puerto de conexión", "Port de connexion", "Porta di connessione", "Porta de conexão", "Bağlantı portu", "Verbindingspoort"),
    "Polling Rate": ("Częstotliwość odczytu", "Abfragerate", "Frecuencia de consulta", "Fréquence d'interrogation", "Frequenza di aggiornamento", "Taxa de consulta", "Sorgulama sıklığı", "Pollingfrequentie"),
    "📐 Player Layout Adjustments": ("📐 Układ odtwarzacza", "📐 Player-Layout anpassen", "📐 Ajustes de diseño del reproductor", "📐 Réglages de mise en page du lecteur", "📐 Regolazioni del layout del lettore", "📐 Ajustes de layout do player", "📐 Oynatıcı düzeni ayarları", "📐 Lay-out van de speler aanpassen"),
    "Scrollbar Margin (px)": ("Margines paska postępu (px)", "Rand der Fortschrittsleiste (px)", "Margen de la barra de progreso (px)", "Marge de la barre de progression (px)", "Margine della barra di avanzamento (px)", "Margem da barra de progresso (px)", "İlerleme çubuğu kenar boşluğu (px)", "Marge van de voortgangsbalk (px)"),
    "Text Indentation (px)": ("Wcięcie tekstu (px)", "Texteinzug (px)", "Sangría del texto (px)", "Retrait du texte (px)", "Rientro del testo (px)", "Recuo do texto (px)", "Metin girintisi (px)", "Tekstinspringing (px)"),
    "Applies to the Standard music player layout: Scrollbar Margin adjusts horizontal padding of the bottom progress bar (default: 2 px); Text Indentation adjusts the left offset of track title & artist next to the media icon (default: 30 px).": (
        "Dotyczy standardowego układu odtwarzacza: margines paska postępu ustawia poziomy odstęp dolnego paska (domyślnie 2 px); wcięcie tekstu ustawia odsunięcie tytułu i wykonawcy od ikony multimediów (domyślnie 30 px).",
        "Gilt für das Standard-Layout des Musikplayers: Der Rand der Fortschrittsleiste legt den horizontalen Abstand der unteren Leiste fest (Standard: 2 px); der Texteinzug legt den linken Abstand von Titel & Interpret neben dem Mediensymbol fest (Standard: 30 px).",
        "Se aplica al diseño estándar del reproductor: el margen de la barra de progreso ajusta el espacio horizontal de la barra inferior (por defecto: 2 px); la sangría del texto ajusta el desplazamiento izquierdo del título y el artista junto al icono (por defecto: 30 px).",
        "S'applique à la disposition standard du lecteur : la marge de la barre de progression règle l'espacement horizontal de la barre du bas (par défaut : 2 px) ; le retrait du texte règle le décalage gauche du titre et de l'artiste à côté de l'icône (par défaut : 30 px).",
        "Vale per il layout standard del lettore: il margine della barra di avanzamento regola lo spazio orizzontale della barra in basso (predefinito: 2 px); il rientro del testo regola lo spostamento a sinistra di titolo e artista accanto all'icona (predefinito: 30 px).",
        "Vale para o layout padrão do player: a margem da barra de progresso ajusta o espaçamento horizontal da barra inferior (padrão: 2 px); o recuo do texto ajusta o deslocamento à esquerda do título e do artista ao lado do ícone (padrão: 30 px).",
        "Standart müzik çalar düzeni için geçerlidir: ilerleme çubuğu kenar boşluğu alttaki çubuğun yatay boşluğunu ayarlar (varsayılan: 2 px); metin girintisi, parça adı ve sanatçının medya simgesine göre soldan uzaklığını ayarlar (varsayılan: 30 px).",
        "Geldt voor de standaardlay-out van de muziekspeler: de marge van de voortgangsbalk bepaalt de horizontale ruimte van de onderste balk (standaard: 2 px); de tekstinspringing bepaalt de linkerafstand van titel en artiest naast het media-icoon (standaard: 30 px).",
    ),

    # --- Hotkeys ------------------------------------------------------------------
    "⌨️ Keyboard Shortcuts": ("⌨️ Skróty klawiszowe", "⌨️ Tastenkürzel", "⌨️ Atajos de teclado", "⌨️ Raccourcis clavier", "⌨️ Scorciatoie da tastiera", "⌨️ Atalhos de teclado", "⌨️ Klavye kısayolları", "⌨️ Sneltoetsen"),
    "Show System Stats": ("Pokaż statystyki systemu", "Systemstatistik zeigen", "Mostrar estadísticas del sistema", "Afficher les stats système", "Mostra statistiche di sistema", "Mostrar estatísticas do sistema", "Sistem istatistiklerini göster", "Systeemstatistieken tonen"),
    "Show Weather": ("Pokaż pogodę", "Wetter zeigen", "Mostrar el tiempo", "Afficher la météo", "Mostra meteo", "Mostrar clima", "Hava durumunu göster", "Weer tonen"),
    "Mute Mic (Primary)": ("Wycisz mikrofon (główny)", "Mikro stummschalten (primär)", "Silenciar micro (principal)", "Couper le micro (principal)", "Silenzia microfono (principale)", "Silenciar microfone (principal)", "Mikrofonu sustur (birincil)", "Microfoon dempen (primair)"),
    "Mute Mic (Optional)": ("Wycisz mikrofon (dodatkowy)", "Mikro stummschalten (optional)", "Silenciar micro (opcional)", "Couper le micro (optionnel)", "Silenzia microfono (opzionale)", "Silenciar microfone (opcional)", "Mikrofonu sustur (isteğe bağlı)", "Microfoon dempen (optioneel)"),
    "🖩 Calculator": ("🖩 Kalkulator", "🖩 Rechner", "🖩 Calculadora", "🖩 Calculatrice", "🖩 Calcolatrice", "🖩 Calculadora", "🖩 Hesap makinesi", "🖩 Rekenmachine"),
    "Toggle Calculator (Ctrl + key)": ("Włącz/wyłącz kalkulator (Ctrl + klawisz)", "Rechner ein/aus (Strg + Taste)", "Activar calculadora (Ctrl + tecla)", "Activer la calculatrice (Ctrl + touche)", "Attiva calcolatrice (Ctrl + tasto)", "Alternar calculadora (Ctrl + tecla)", "Hesap makinesini aç/kapat (Ctrl + tuş)", "Rekenmachine aan/uit (Ctrl + toets)"),
    "Set": ("Ustaw", "Festlegen", "Asignar", "Définir", "Imposta", "Definir", "Ata", "Instellen"),
    "Press a key… (Esc cancels)": ("Naciśnij klawisz… (Esc anuluje)", "Taste drücken… (Esc bricht ab)", "Pulsa una tecla… (Esc cancela)", "Appuyez sur une touche… (Échap annule)", "Premi un tasto… (Esc annulla)", "Pressione uma tecla… (Esc cancela)", "Bir tuşa basın… (Esc iptal eder)", "Druk op een toets… (Esc annuleert)"),

    # --- Advanced -----------------------------------------------------------------
    "🔧 System & Diagnostics": ("🔧 System i diagnostyka", "🔧 System & Diagnose", "🔧 Sistema y diagnóstico", "🔧 Système et diagnostic", "🔧 Sistema e diagnostica", "🔧 Sistema e diagnóstico", "🔧 Sistem ve tanılama", "🔧 Systeem & diagnose"),
    "Auto-Launch SteelSeries GG": ("Automatycznie uruchamiaj SteelSeries GG", "SteelSeries GG automatisch starten", "Iniciar SteelSeries GG automáticamente", "Lancer SteelSeries GG automatiquement", "Avvia SteelSeries GG automaticamente", "Iniciar o SteelSeries GG automaticamente", "SteelSeries GG'yi otomatik başlat", "SteelSeries GG automatisch starten"),
    "Enable Headset HID Sync": ("Włącz synchronizację HID słuchawek", "Headset-HID-Sync aktivieren", "Activar sincronización HID de auriculares", "Activer la synchro HID du casque", "Attiva sincronizzazione HID delle cuffie", "Ativar sincronização HID do headset", "Kulaklık HID eşitlemesini etkinleştir", "Headset-HID-sync inschakelen"),
    "Enable Diagnostic Debug Logging": ("Włącz szczegółowe logi diagnostyczne", "Diagnose-Debugprotokoll aktivieren", "Activar registro de depuración", "Activer la journalisation de débogage", "Attiva log di debug diagnostico", "Ativar log de depuração", "Tanılama hata ayıklama günlüğünü etkinleştir", "Diagnostische debuglogboeken inschakelen"),
    "🎙️ Discord Voice & Mute Icons": ("🎙️ Głos Discord i ikony wyciszenia", "🎙️ Discord-Sprache & Stummsymbole", "🎙️ Voz de Discord e iconos de silencio", "🎙️ Voix Discord et icônes de sourdine", "🎙️ Voce di Discord e icone muto", "🎙️ Voz do Discord e ícones de mudo", "🎙️ Discord sesi ve sessiz simgeleri", "🎙️ Discord-spraak & dempicoontjes"),
    "Mock Discord Mode (Local Mute Icons without OAuth)": ("Tryb próbny Discord (lokalne ikony bez OAuth)", "Discord-Testmodus (lokale Stummsymbole ohne OAuth)", "Modo Discord simulado (iconos locales sin OAuth)", "Mode Discord simulé (icônes locales sans OAuth)", "Modalità Discord simulata (icone locali senza OAuth)", "Modo Discord simulado (ícones locais sem OAuth)", "Sahte Discord modu (OAuth olmadan yerel simgeler)", "Discord-testmodus (lokale dempicoontjes zonder OAuth)"),
    "🎤 Test Mic Mute on OLED": ("🎤 Testuj wyciszenie mikrofonu na OLED", "🎤 Mikro-Stumm auf dem OLED testen", "🎤 Probar silencio de micro en el OLED", "🎤 Tester la coupure du micro sur l'OLED", "🎤 Prova muto microfono sull'OLED", "🎤 Testar microfone mudo no OLED", "🎤 OLED'de mikrofon susturmayı test et", "🎤 Microfoondemping op OLED testen"),
    "🔇 Test Deafen on OLED": ("🔇 Testuj wyciszenie dźwięku na OLED", "🔇 Taubschaltung auf dem OLED testen", "🔇 Probar ensordecer en el OLED", "🔇 Tester la sourdine sur l'OLED", "🔇 Prova silenzio audio sull'OLED", "🔇 Testar som mudo no OLED", "🔇 OLED'de sesi kapatmayı test et", "🔇 Geluid dempen op OLED testen"),
    "Current OLED Preview: Mic = {mic}  •  Speaker = {speaker}": ("Podgląd OLED: mikrofon = {mic}  •  głośnik = {speaker}", "Aktuelle OLED-Vorschau: Mikro = {mic}  •  Lautsprecher = {speaker}", "Vista previa del OLED: micro = {mic}  •  altavoz = {speaker}", "Aperçu OLED : micro = {mic}  •  haut-parleur = {speaker}", "Anteprima OLED: microfono = {mic}  •  altoparlante = {speaker}", "Prévia do OLED: microfone = {mic}  •  alto-falante = {speaker}", "OLED önizlemesi: mikrofon = {mic}  •  hoparlör = {speaker}", "OLED-voorbeeld: microfoon = {mic}  •  luidspreker = {speaker}"),
    "Muted (mic_off)": ("Wyciszony (mic_off)", "Stumm (mic_off)", "Silenciado (mic_off)", "Coupé (mic_off)", "Muto (mic_off)", "Mudo (mic_off)", "Sessiz (mic_off)", "Gedempt (mic_off)"),
    "Active (mic_on)": ("Aktywny (mic_on)", "Aktiv (mic_on)", "Activo (mic_on)", "Actif (mic_on)", "Attivo (mic_on)", "Ativo (mic_on)", "Etkin (mic_on)", "Actief (mic_on)"),
    "Deafened (speaker_mute)": ("Wyciszony (speaker_mute)", "Taub (speaker_mute)", "Ensordecido (speaker_mute)", "Sourdine (speaker_mute)", "Silenziato (speaker_mute)", "Som desligado (speaker_mute)", "Ses kapalı (speaker_mute)", "Doof (speaker_mute)"),
    "Normal (speaker_on)": ("Normalny (speaker_on)", "Normal (speaker_on)", "Normal (speaker_on)", "Normal (speaker_on)", "Normale (speaker_on)", "Normal (speaker_on)", "Normal (speaker_on)", "Normaal (speaker_on)"),
    "Discord Port": ("Port Discord", "Discord-Port", "Puerto de Discord", "Port Discord", "Porta Discord", "Porta do Discord", "Discord portu", "Discord-poort"),
    "🔗 Connect Discord": ("🔗 Połącz z Discordem", "🔗 Discord verbinden", "🔗 Conectar Discord", "🔗 Connecter Discord", "🔗 Collega Discord", "🔗 Conectar Discord", "🔗 Discord'u bağla", "🔗 Discord koppelen"),
    "🌐 Developer Portal": ("🌐 Portal deweloperów", "🌐 Entwicklerportal", "🌐 Portal de desarrolladores", "🌐 Portail développeur", "🌐 Portale sviluppatori", "🌐 Portal do desenvolvedor", "🌐 Geliştirici portalı", "🌐 Ontwikkelaarsportaal"),
    "📋 Copy Redirect URI": ("📋 Kopiuj Redirect URI", "📋 Redirect-URI kopieren", "📋 Copiar Redirect URI", "📋 Copier la Redirect URI", "📋 Copia Redirect URI", "📋 Copiar Redirect URI", "📋 Redirect URI'yi kopyala", "📋 Redirect-URI kopiëren"),
    "Copied": ("Skopiowano", "Kopiert", "Copiado", "Copié", "Copiato", "Copiado", "Kopyalandı", "Gekopieerd"),
    "Redirect URI copied to clipboard:\n\n{uri}\n\nPaste this into OAuth2 -> Redirects in the Discord Developer Portal.": (
        "Redirect URI skopiowano do schowka:\n\n{uri}\n\nWklej go w OAuth2 -> Redirects w Discord Developer Portal.",
        "Redirect-URI in die Zwischenablage kopiert:\n\n{uri}\n\nFüge sie im Discord Developer Portal unter OAuth2 -> Redirects ein.",
        "Redirect URI copiada al portapapeles:\n\n{uri}\n\nPégala en OAuth2 -> Redirects del Discord Developer Portal.",
        "Redirect URI copiée dans le presse-papiers :\n\n{uri}\n\nCollez-la dans OAuth2 -> Redirects du Discord Developer Portal.",
        "Redirect URI copiato negli appunti:\n\n{uri}\n\nIncollalo in OAuth2 -> Redirects nel Discord Developer Portal.",
        "Redirect URI copiada para a área de transferência:\n\n{uri}\n\nCole em OAuth2 -> Redirects no Discord Developer Portal.",
        "Redirect URI panoya kopyalandı:\n\n{uri}\n\nDiscord Developer Portal'da OAuth2 -> Redirects alanına yapıştırın.",
        "Redirect-URI gekopieerd naar het klembord:\n\n{uri}\n\nPlak deze in het Discord Developer Portal onder OAuth2 -> Redirects.",
    ),
    "Discord App ID Required": ("Wymagane Discord App ID", "Discord App ID erforderlich", "Se necesita el Discord App ID", "Discord App ID requis", "Discord App ID obbligatorio", "Discord App ID obrigatório", "Discord App ID gerekli", "Discord App ID vereist"),
    "Discord App ID is empty or invalid (Discord requires a numeric 17-20 digit Application ID / Snowflake).\n\nHow to set up Discord RPC (takes ~1 minute):\n1. Open Discord Developer Portal (https://discord.com/developers/applications) and click 'New Application'.\n2. Go to the 'OAuth2' tab:\n   • Copy 'Client ID' -> paste into 'Discord App ID'\n   • Click 'Reset Secret' -> copy & paste into 'Discord Client Secret'\n   • Under 'Redirects', add: {redirect_uri} and click 'Save Changes'.\n3. Click '🔗 Connect Discord' again.\n\nWould you like to open the Discord Developer Portal now (and copy the Redirect URI to clipboard)?": (
        "Discord App ID jest puste lub nieprawidłowe (Discord wymaga liczbowego, 17–20-cyfrowego Application ID / Snowflake).\n\nJak skonfigurować Discord RPC (około minuty):\n1. Otwórz Discord Developer Portal (https://discord.com/developers/applications) i kliknij 'New Application'.\n2. Przejdź do zakładki 'OAuth2':\n   • Skopiuj 'Client ID' -> wklej w 'Discord App ID'\n   • Kliknij 'Reset Secret' -> skopiuj i wklej w 'Discord Client Secret'\n   • W sekcji 'Redirects' dodaj: {redirect_uri} i kliknij 'Save Changes'.\n3. Kliknij ponownie '🔗 Połącz z Discordem'.\n\nOtworzyć teraz Discord Developer Portal (i skopiować Redirect URI do schowka)?",
        "Discord App ID ist leer oder ungültig (Discord erwartet eine numerische, 17- bis 20-stellige Application ID / Snowflake).\n\nSo richtest du Discord RPC ein (dauert ca. 1 Minute):\n1. Öffne das Discord Developer Portal (https://discord.com/developers/applications) und klicke auf 'New Application'.\n2. Wechsle zum Tab 'OAuth2':\n   • 'Client ID' kopieren -> in 'Discord App ID' einfügen\n   • 'Reset Secret' klicken -> kopieren & in 'Discord Client Secret' einfügen\n   • Unter 'Redirects' {redirect_uri} hinzufügen und 'Save Changes' klicken.\n3. Klicke erneut auf '🔗 Discord verbinden'.\n\nMöchtest du das Discord Developer Portal jetzt öffnen (und die Redirect-URI in die Zwischenablage kopieren)?",
        "El Discord App ID está vacío o no es válido (Discord requiere un Application ID / Snowflake numérico de 17 a 20 dígitos).\n\nCómo configurar Discord RPC (aprox. 1 minuto):\n1. Abre el Discord Developer Portal (https://discord.com/developers/applications) y haz clic en 'New Application'.\n2. Ve a la pestaña 'OAuth2':\n   • Copia 'Client ID' -> pégalo en 'Discord App ID'\n   • Haz clic en 'Reset Secret' -> cópialo y pégalo en 'Discord Client Secret'\n   • En 'Redirects', añade: {redirect_uri} y haz clic en 'Save Changes'.\n3. Vuelve a hacer clic en '🔗 Conectar Discord'.\n\n¿Quieres abrir ahora el Discord Developer Portal (y copiar la Redirect URI al portapapeles)?",
        "Le Discord App ID est vide ou invalide (Discord exige un Application ID / Snowflake numérique de 17 à 20 chiffres).\n\nConfigurer Discord RPC (environ 1 minute) :\n1. Ouvrez le Discord Developer Portal (https://discord.com/developers/applications) et cliquez sur 'New Application'.\n2. Allez dans l'onglet 'OAuth2' :\n   • Copiez 'Client ID' -> collez-le dans 'Discord App ID'\n   • Cliquez sur 'Reset Secret' -> copiez-le et collez-le dans 'Discord Client Secret'\n   • Sous 'Redirects', ajoutez : {redirect_uri} puis cliquez sur 'Save Changes'.\n3. Cliquez à nouveau sur '🔗 Connecter Discord'.\n\nOuvrir maintenant le Discord Developer Portal (et copier la Redirect URI dans le presse-papiers) ?",
        "Il Discord App ID è vuoto o non valido (Discord richiede un Application ID / Snowflake numerico di 17-20 cifre).\n\nCome configurare Discord RPC (circa 1 minuto):\n1. Apri il Discord Developer Portal (https://discord.com/developers/applications) e fai clic su 'New Application'.\n2. Vai alla scheda 'OAuth2':\n   • Copia 'Client ID' -> incollalo in 'Discord App ID'\n   • Fai clic su 'Reset Secret' -> copialo e incollalo in 'Discord Client Secret'\n   • In 'Redirects' aggiungi: {redirect_uri} e fai clic su 'Save Changes'.\n3. Fai di nuovo clic su '🔗 Collega Discord'.\n\nVuoi aprire ora il Discord Developer Portal (e copiare il Redirect URI negli appunti)?",
        "O Discord App ID está vazio ou é inválido (o Discord exige um Application ID / Snowflake numérico de 17 a 20 dígitos).\n\nComo configurar o Discord RPC (cerca de 1 minuto):\n1. Abra o Discord Developer Portal (https://discord.com/developers/applications) e clique em 'New Application'.\n2. Vá até a aba 'OAuth2':\n   • Copie o 'Client ID' -> cole em 'Discord App ID'\n   • Clique em 'Reset Secret' -> copie e cole em 'Discord Client Secret'\n   • Em 'Redirects', adicione: {redirect_uri} e clique em 'Save Changes'.\n3. Clique novamente em '🔗 Conectar Discord'.\n\nDeseja abrir agora o Discord Developer Portal (e copiar a Redirect URI para a área de transferência)?",
        "Discord App ID boş veya geçersiz (Discord 17-20 haneli sayısal bir Application ID / Snowflake ister).\n\nDiscord RPC nasıl kurulur (yaklaşık 1 dakika):\n1. Discord Developer Portal'ı açın (https://discord.com/developers/applications) ve 'New Application'a tıklayın.\n2. 'OAuth2' sekmesine gidin:\n   • 'Client ID'yi kopyalayın -> 'Discord App ID' alanına yapıştırın\n   • 'Reset Secret'a tıklayın -> kopyalayıp 'Discord Client Secret' alanına yapıştırın\n   • 'Redirects' altına {redirect_uri} ekleyin ve 'Save Changes'a tıklayın.\n3. '🔗 Discord'u bağla' düğmesine yeniden tıklayın.\n\nDiscord Developer Portal şimdi açılsın mı (ve Redirect URI panoya kopyalansın mı)?",
        "De Discord App ID is leeg of ongeldig (Discord verwacht een numerieke Application ID / Snowflake van 17-20 cijfers).\n\nDiscord RPC instellen (ongeveer 1 minuut):\n1. Open het Discord Developer Portal (https://discord.com/developers/applications) en klik op 'New Application'.\n2. Ga naar het tabblad 'OAuth2':\n   • Kopieer 'Client ID' -> plak in 'Discord App ID'\n   • Klik op 'Reset Secret' -> kopieer en plak in 'Discord Client Secret'\n   • Voeg onder 'Redirects' {redirect_uri} toe en klik op 'Save Changes'.\n3. Klik opnieuw op '🔗 Discord koppelen'.\n\nWil je het Discord Developer Portal nu openen (en de Redirect-URI naar het klembord kopiëren)?",
    ),
    "Discord Client Secret Required": ("Wymagany Discord Client Secret", "Discord Client Secret erforderlich", "Se necesita el Discord Client Secret", "Discord Client Secret requis", "Discord Client Secret obbligatorio", "Discord Client Secret obrigatório", "Discord Client Secret gerekli", "Discord Client Secret vereist"),
    "Please enter your 'Discord Client Secret' (from the OAuth2 tab in Discord Developer Portal) before connecting.\n\nAlso make sure '{redirect_uri}' is added under OAuth2 -> Redirects in your Discord Application.": (
        "Przed połączeniem wpisz 'Discord Client Secret' (z zakładki OAuth2 w Discord Developer Portal).\n\nUpewnij się też, że '{redirect_uri}' jest dodany w OAuth2 -> Redirects w twojej aplikacji Discord.",
        "Bitte gib vor dem Verbinden dein 'Discord Client Secret' ein (aus dem Tab OAuth2 im Discord Developer Portal).\n\nAchte außerdem darauf, dass '{redirect_uri}' in deiner Discord-Anwendung unter OAuth2 -> Redirects eingetragen ist.",
        "Introduce tu 'Discord Client Secret' (de la pestaña OAuth2 del Discord Developer Portal) antes de conectar.\n\nAsegúrate también de que '{redirect_uri}' esté añadido en OAuth2 -> Redirects de tu aplicación de Discord.",
        "Saisissez votre 'Discord Client Secret' (onglet OAuth2 du Discord Developer Portal) avant de vous connecter.\n\nVérifiez aussi que '{redirect_uri}' est ajouté dans OAuth2 -> Redirects de votre application Discord.",
        "Inserisci il tuo 'Discord Client Secret' (dalla scheda OAuth2 del Discord Developer Portal) prima di collegarti.\n\nAssicurati anche che '{redirect_uri}' sia aggiunto in OAuth2 -> Redirects della tua applicazione Discord.",
        "Informe o seu 'Discord Client Secret' (da aba OAuth2 do Discord Developer Portal) antes de conectar.\n\nVerifique também se '{redirect_uri}' foi adicionado em OAuth2 -> Redirects no seu aplicativo do Discord.",
        "Bağlanmadan önce 'Discord Client Secret' değerini girin (Discord Developer Portal'daki OAuth2 sekmesinden).\n\nAyrıca Discord uygulamanızda OAuth2 -> Redirects altına '{redirect_uri}' eklendiğinden emin olun.",
        "Vul vóór het koppelen je 'Discord Client Secret' in (uit het tabblad OAuth2 in het Discord Developer Portal).\n\nZorg er ook voor dat '{redirect_uri}' in je Discord-applicatie onder OAuth2 -> Redirects staat.",
    ),

    # --- Logs / Backups / Save ----------------------------------------------------
    "📄 Application Logs": ("📄 Logi aplikacji", "📄 Anwendungsprotokolle", "📄 Registros de la aplicación", "📄 Journaux de l'application", "📄 Log dell'applicazione", "📄 Logs do aplicativo", "📄 Uygulama günlükleri", "📄 Applicatielogboeken"),
    "🔄 Refresh": ("🔄 Odśwież", "🔄 Aktualisieren", "🔄 Actualizar", "🔄 Actualiser", "🔄 Aggiorna", "🔄 Atualizar", "🔄 Yenile", "🔄 Vernieuwen"),
    "📂 Open Folder": ("📂 Otwórz folder", "📂 Ordner öffnen", "📂 Abrir carpeta", "📂 Ouvrir le dossier", "📂 Apri cartella", "📂 Abrir pasta", "📂 Klasörü aç", "📂 Map openen"),
    "💾 SteelSeries Backups": ("💾 Kopie zapasowe SteelSeries", "💾 SteelSeries-Backups", "💾 Copias de seguridad de SteelSeries", "💾 Sauvegardes SteelSeries", "💾 Backup di SteelSeries", "💾 Backups do SteelSeries", "💾 SteelSeries yedekleri", "💾 SteelSeries-back-ups"),
    "🛡️ Backup Now": ("🛡️ Utwórz kopię teraz", "🛡️ Jetzt sichern", "🛡️ Crear copia ahora", "🛡️ Sauvegarder maintenant", "🛡️ Esegui backup ora", "🛡️ Fazer backup agora", "🛡️ Şimdi yedekle", "🛡️ Nu back-up maken"),
    "Delete": ("Usuń", "Löschen", "Eliminar", "Supprimer", "Elimina", "Excluir", "Sil", "Verwijderen"),
    "Delete backup?": ("Usunąć kopię zapasową?", "Backup löschen?", "¿Eliminar la copia de seguridad?", "Supprimer la sauvegarde ?", "Eliminare il backup?", "Excluir o backup?", "Yedek silinsin mi?", "Back-up verwijderen?"),
    "Success": ("Gotowe", "Erfolg", "Listo", "Succès", "Fatto", "Sucesso", "Başarılı", "Gelukt"),
    "Settings saved!": ("Ustawienia zapisane!", "Einstellungen gespeichert!", "¡Ajustes guardados!", "Paramètres enregistrés !", "Impostazioni salvate!", "Configurações salvas!", "Ayarlar kaydedildi!", "Instellingen opgeslagen!"),
    "Error": ("Błąd", "Fehler", "Error", "Erreur", "Errore", "Erro", "Hata", "Fout"),
    "Failed to save: {error}": ("Nie udało się zapisać: {error}", "Speichern fehlgeschlagen: {error}", "No se pudo guardar: {error}", "Échec de l'enregistrement : {error}", "Salvataggio non riuscito: {error}", "Falha ao salvar: {error}", "Kaydedilemedi: {error}", "Opslaan mislukt: {error}"),
}

TRANSLATIONS = {
    english: dict(zip(_ORDER, values)) for english, values in _TABLE.items()
}


def windows_ui_language():
    """Supported language of the Windows display language, English otherwise."""
    try:
        lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        return _WINDOWS_PRIMARY.get(lang_id & 0x3FF, "EN")
    except Exception:
        return "EN"


def resolve_language(preference):
    """'Auto' (or anything unknown) -> the Windows language; a supported code -> itself."""
    code = str(preference or "Auto").strip().upper()
    if code in SUPPORTED_LANGUAGES:
        return code
    return windows_ui_language()


def placeholders(text):
    """Names of the {placeholders} in a format string."""
    return {field for _literal, field, _spec, _conv in string.Formatter().parse(text) if field}


def translate(text, lang, **kwargs):
    """Translated text (English fallback), with {placeholders} filled from kwargs."""
    out = text
    if lang != "EN":
        out = TRANSLATIONS.get(text, {}).get(lang) or text
    if kwargs:
        try:
            return out.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            logger.debug("Bad placeholders in %s translation of %r", lang, text)
            return text.format(**kwargs)
    return out
