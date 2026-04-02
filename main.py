import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QGridLayout, 
                             QGroupBox, QScrollArea, QMessageBox, QDialog, 
                             QRadioButton, QButtonGroup, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap, QPalette, QColor

from models.oyuncu import Kullanici, Bilgisayar
from strategies.kart_secme_stratejisi import KolayStrateji, OrtaStrateji
from utils.veri_okuyucu import VeriOkuyucu
from utils.oyun_yonetici import OyunYonetici
from utils.mac_istatistik import MacIstatistik


class KartWidget(QFrame):
    """Tek bir kart için widget"""
    
    clicked = pyqtSignal(object)
    
    def __init__(self, kart, secileBilir=True, parent=None):
        super().__init__(parent)
        self.kart = kart
        self.secileBilir = secileBilir
        self.setupUI()
        
    def setupUI(self):
        """Kart arayüzünü oluşturur"""
        self.setFrameStyle(QFrame.Box | QFrame.Raised)
        self.setLineWidth(2)
        
        layout = QVBoxLayout()
        layout.setSpacing(5)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Branş ve seviye
        bransLabel = QLabel(f"⚽ {self.kart.getBrans()} | Seviye {self.kart.seviye}")
        bransLabel.setAlignment(Qt.AlignCenter)
        bransFont = QFont()
        bransFont.setBold(True)
        bransLabel.setFont(bransFont)
        layout.addWidget(bransLabel)
        
        # İsim
        isimLabel = QLabel(self.kart.sporcuAdi)
        isimLabel.setAlignment(Qt.AlignCenter)
        isimFont = QFont()
        isimFont.setPointSize(12)
        isimFont.setBold(True)
        isimLabel.setFont(isimFont)
        layout.addWidget(isimLabel)
        
        # Takım
        takimLabel = QLabel(self.kart.sporcuTakim)
        takimLabel.setAlignment(Qt.AlignCenter)
        takimLabel.setStyleSheet("color: #666;")
        layout.addWidget(takimLabel)
        
        # Özellikler
        ozellikler = self.kart.sporcuPuaniGoster()
        for ozellik, deger in ozellikler.items():
            if ozellik == 'dayaniklilik':
                continue
            ozellikWidget = QLabel(f"{ozellik.capitalize()}: {deger}")
            ozellikWidget.setAlignment(Qt.AlignCenter)
            layout.addWidget(ozellikWidget)
        
        # Dayanıklılık
        dayaniklilikLabel = QLabel(f"Dayanıklılık: {self.kart.dayaniklilik}")
        dayaniklilikLabel.setAlignment(Qt.AlignCenter)
        dayaniklilikLabel.setStyleSheet("font-weight: bold;")
        layout.addWidget(dayaniklilikLabel)
        
        # Enerji (renkli)
        enerjiText = f"Enerji: {self.kart.enerji}/{self.kart.maxEnerji}"
        enerjiLabel = QLabel(enerjiText)
        enerjiLabel.setAlignment(Qt.AlignCenter)
        
        if self.kart.enerji > 70:
            enerjiLabel.setStyleSheet("color: green; font-weight: bold;")
        elif self.kart.enerji >= 40:
            enerjiLabel.setStyleSheet("color: orange; font-weight: bold;")
        elif self.kart.enerji > 20:
            enerjiLabel.setStyleSheet("color: red; font-weight: bold;")
        else:
            enerjiLabel.setStyleSheet("color: darkred; font-weight: bold; background-color: #ffcccc;")
            enerjiLabel.setText(f"{enerjiText} ⚠ KRİTİK")
        
        layout.addWidget(enerjiLabel)
        
        # Özel yetenek
        if self.kart.ozelYetenek.ad != "Yok":
            yetenekLabel = QLabel(f"🌟 {self.kart.ozelYetenek.ad}")
            yetenekLabel.setAlignment(Qt.AlignCenter)
            yetenekLabel.setStyleSheet("color: #0066cc; font-weight: bold; background-color: #e6f2ff; padding: 3px;")
            layout.addWidget(yetenekLabel)
        
        # İstatistikler
        istatistikText = f"K:{self.kart.kazanmaSayisi} | M:{self.kart.kaybetmeSayisi} | B:{self.kart.beraberlikSayisi}"
        istatistikLabel = QLabel(istatistikText)
        istatistikLabel.setAlignment(Qt.AlignCenter)
        istatistikLabel.setStyleSheet("font-size: 9px; color: #888;")
        layout.addWidget(istatistikLabel)
        
        self.setLayout(layout)
        
        # Stil
        if not self.kart.oynanabilirMi():
            self.setStyleSheet("background-color: #cccccc; border: 2px solid #999;")
        elif self.secileBilir:
            self.setStyleSheet("""
                QFrame {
                    background-color: #f0f8ff;
                    border: 2px solid #4CAF50;
                    border-radius: 8px;
                }
                QFrame:hover {
                    background-color: #e1f5e1;
                    border: 3px solid #4CAF50;
                }
            """)
        else:
            self.setStyleSheet("""
                QFrame {
                    background-color: #fff0f0;
                    border: 2px solid #f44336;
                    border-radius: 8px;
                }
            """)
        
        self.setMinimumWidth(200)
        self.setMaximumWidth(250)
        self.setCursor(Qt.PointingHandCursor if self.secileBilir and self.kart.oynanabilirMi() else Qt.ArrowCursor)
    
    def mousePressEvent(self, event):
        """Karta tıklandığında sinyal gönderir"""
        if self.secileBilir and self.kart.oynanabilirMi():
            self.clicked.emit(self.kart)


class AnaEkran(QMainWindow):
    """Ana oyun ekranı"""
    
    def __init__(self):
        super().__init__()
        self.oyunBaslamadi = True
        self.bilgisayarKartlariGoster = False
        self.setupUI()
        
    def setupUI(self):
        """Ana ekran arayüzünü oluşturur"""
        self.setWindowTitle("Akıllı Sporcu Kart Ligi Simülasyonu")
        self.setGeometry(100, 100, 1400, 900)
        
        # Ana widget
        anaWidget = QWidget()
        self.setCentralWidget(anaWidget)
        
        mainLayout = QVBoxLayout()
        anaWidget.setLayout(mainLayout)
        
        # Başlık
        baslikLabel = QLabel("🏆 AKILLI SPORCU KART LİGİ 🏆")
        baslikLabel.setAlignment(Qt.AlignCenter)
        baslikFont = QFont()
        baslikFont.setPointSize(20)
        baslikFont.setBold(True)
        baslikLabel.setFont(baslikFont)
        baslikLabel.setStyleSheet("color: #2c3e50; padding: 15px; background-color: #ecf0f1; border-radius: 8px;")
        mainLayout.addWidget(baslikLabel)
        
        # Oyun başlat butonu
        self.baslatButton = QPushButton("Yeni Oyun Başlat")
        self.baslatButton.setFixedHeight(50)
        self.baslatButton.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.baslatButton.clicked.connect(self.zorlukSecDialog)
        mainLayout.addWidget(self.baslatButton)
        
        # Bilgi paneli
        self.bilgiPanel = self.bilgiPanelOlustur()
        mainLayout.addWidget(self.bilgiPanel)
        
        # Kartlar bölümü
        kartlarWidget = QWidget()
        kartlarLayout = QVBoxLayout()
        kartlarWidget.setLayout(kartlarLayout)
        
        # Kullanıcı kartları
        self.kullaniciGroup = QGroupBox("SİZİN KARTLARINIZ")
        self.kullaniciGroup.setStyleSheet("QGroupBox { font-weight: bold; font-size: 14px; }")
        kullaniciLayout = QHBoxLayout()
        
        self.kullaniciScroll = QScrollArea()
        self.kullaniciScroll.setWidgetResizable(True)
        self.kullaniciScroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.kullaniciScroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.kullaniciScroll.setMinimumHeight(350)
        
        self.kullaniciKartlarWidget = QWidget()
        self.kullaniciKartlarLayout = QHBoxLayout()
        self.kullaniciKartlarWidget.setLayout(self.kullaniciKartlarLayout)
        self.kullaniciScroll.setWidget(self.kullaniciKartlarWidget)
        
        kullaniciLayout.addWidget(self.kullaniciScroll)
        self.kullaniciGroup.setLayout(kullaniciLayout)
        kartlarLayout.addWidget(self.kullaniciGroup)
        
        # Bilgisayar kartları
        bilgisayarHeader = QHBoxLayout()
        self.bilgisayarGroup = QGroupBox("BİLGİSAYARIN KARTLARI")
        self.bilgisayarGroup.setStyleSheet("QGroupBox { font-weight: bold; font-size: 14px; }")
        
        # Bilgisayar kartlarını göster/gizle butonu
        self.gosterGizleButton = QPushButton("Bilgisayar Kartlarını Göster")
        self.gosterGizleButton.clicked.connect(self.bilgisayarKartlariToggle)
        self.gosterGizleButton.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-weight: bold;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)
        
        bilgisayarLayout = QVBoxLayout()
        bilgisayarLayout.addWidget(self.gosterGizleButton)
        
        self.bilgisayarScroll = QScrollArea()
        self.bilgisayarScroll.setWidgetResizable(True)
        self.bilgisayarScroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.bilgisayarScroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.bilgisayarScroll.setMinimumHeight(350)
        self.bilgisayarScroll.setVisible(False)
        
        self.bilgisayarKartlarWidget = QWidget()
        self.bilgisayarKartlarLayout = QHBoxLayout()
        self.bilgisayarKartlarWidget.setLayout(self.bilgisayarKartlarLayout)
        self.bilgisayarScroll.setWidget(self.bilgisayarKartlarWidget)
        
        bilgisayarLayout.addWidget(self.bilgisayarScroll)
        self.bilgisayarGroup.setLayout(bilgisayarLayout)
        kartlarLayout.addWidget(self.bilgisayarGroup)
        
        mainLayout.addWidget(kartlarWidget)
        
    def bilgiPanelOlustur(self):
        """Üst bilgi panelini oluşturur"""
        panel = QGroupBox()
        layout = QHBoxLayout()
        
        # Kullanıcı bilgileri
        self.kullaniciSkorLabel = QLabel("Kullanıcı Skoru: 0")
        self.kullaniciSkorLabel.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
        
        self.kullaniciMoralLabel = QLabel("Moral: Normal (75)")
        self.kullaniciMoralLabel.setStyleSheet("font-size: 14px;")
        
        self.kullaniciKalanKartLabel = QLabel("Kalan Kart: 0")
        self.kullaniciKalanKartLabel.setStyleSheet("font-size: 14px;")
        
        kullaniciLayout = QVBoxLayout()
        kullaniciLayout.addWidget(self.kullaniciSkorLabel)
        kullaniciLayout.addWidget(self.kullaniciMoralLabel)
        kullaniciLayout.addWidget(self.kullaniciKalanKartLabel)
        layout.addLayout(kullaniciLayout)
        
        # Orta bilgiler
        ortaLayout = QVBoxLayout()
        self.turBilgiLabel = QLabel("Hoş Geldiniz!")
        self.turBilgiLabel.setAlignment(Qt.AlignCenter)
        turFont = QFont()
        turFont.setPointSize(14)
        turFont.setBold(True)
        self.turBilgiLabel.setFont(turFont)
        self.turBilgiLabel.setStyleSheet("padding: 10px; background-color: #3498db; color: white; border-radius: 8px;")
        ortaLayout.addWidget(self.turBilgiLabel)
        
        self.sonucLabel = QLabel("")
        self.sonucLabel.setAlignment(Qt.AlignCenter)
        self.sonucLabel.setWordWrap(True)
        self.sonucLabel.setStyleSheet("font-size: 13px; padding: 10px;")
        ortaLayout.addWidget(self.sonucLabel)
        
        layout.addLayout(ortaLayout)
        
        # Bilgisayar bilgileri
        self.bilgisayarSkorLabel = QLabel("Bilgisayar Skoru: 0")
        self.bilgisayarSkorLabel.setStyleSheet("font-size: 16px; font-weight: bold; color: #f44336;")
        
        self.bilgisayarMoralLabel = QLabel("Moral: Normal (75)")
        self.bilgisayarMoralLabel.setStyleSheet("font-size: 14px;")
        
        self.bilgisayarKalanKartLabel = QLabel("Kalan Kart: 0")
        self.bilgisayarKalanKartLabel.setStyleSheet("font-size: 14px;")
        
        bilgisayarLayout = QVBoxLayout()
        bilgisayarLayout.addWidget(self.bilgisayarSkorLabel)
        bilgisayarLayout.addWidget(self.bilgisayarMoralLabel)
        bilgisayarLayout.addWidget(self.bilgisayarKalanKartLabel)
        layout.addLayout(bilgisayarLayout)
        
        panel.setLayout(layout)
        panel.setStyleSheet("QGroupBox { border: 2px solid #bdc3c7; border-radius: 8px; margin-top: 10px; padding: 15px; }")
        return panel
    
    def zorlukSecDialog(self):
        """Zorluk seviyesi seçme dialogu"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Zorluk Seviyesi Seç")
        dialog.setModal(True)
        
        layout = QVBoxLayout()
        
        baslik = QLabel("Lütfen zorluk seviyesi seçin:")
        baslik.setStyleSheet("font-size: 14px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(baslik)
        
        buttonGroup = QButtonGroup(dialog)
        
        kolayRadio = QRadioButton("Kolay (Rastgele kart seçimi)")
        ortaRadio = QRadioButton("Orta (Akıllı strateji)")
        
        kolayRadio.setChecked(True)
        
        buttonGroup.addButton(kolayRadio, 1)
        buttonGroup.addButton(ortaRadio, 2)
        
        layout.addWidget(kolayRadio)
        layout.addWidget(ortaRadio)
        
        baslatBtn = QPushButton("Oyunu Başlat")
        baslatBtn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 10px;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        def oyunuBaslat():
            zorluk = buttonGroup.checkedId()
            dialog.accept()
            self.yeniOyunBaslat(zorluk)
        
        baslatBtn.clicked.connect(oyunuBaslat)
        layout.addWidget(baslatBtn)
        
        dialog.setLayout(layout)
        dialog.exec_()
    
    def yeniOyunBaslat(self, zorluk):
        """Yeni oyun başlatır"""
        # Verileri yükle
        sporcular = VeriOkuyucu.dosyadanOku("data/sporcular.txt")
        
        if len(sporcular) < 24:
            QMessageBox.critical(self, "Hata", 
                               f"Yeterli sporcu yüklenemedi. En az 24 sporcu gerekli, yüklenen: {len(sporcular)}")
            return
        
        # Oyuncuları oluştur
        self.kullanici = Kullanici()
        
        strateji = KolayStrateji() if zorluk == 1 else OrtaStrateji()
        self.bilgisayar = Bilgisayar(strateji)
        
        # Kartları dağıt
        VeriOkuyucu.kartDagit(sporcular, self.kullanici, self.bilgisayar)
        
        # Oyun yöneticisi oluştur
        self.istatistik = MacIstatistik()
        self.oyunYonetici = OyunYonetici(self.kullanici, self.bilgisayar, self.istatistik)
        
        # UI güncelle
        self.baslatButton.setEnabled(False)
        self.oyunBaslamadi = False
        self.kartlariGoster()
        self.bilgiPaneliGuncelle()
        
        zorlukText = "Kolay" if zorluk == 1 else "Orta"
        self.turBilgiLabel.setText(f"Tur 1 | Branş: {self.oyunYonetici.siradakiBrans()} | Zorluk: {zorlukText}")
        self.sonucLabel.setText("Kartınızı seçin!")
    
    def kartlariGoster(self):
        """Kartları ekranda gösterir"""
        # Kullanıcı kartlarını temizle
        while self.kullaniciKartlarLayout.count():
            item = self.kullaniciKartlarLayout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Kullanıcı kartlarını ekle
        siradakiBrans = self.oyunYonetici.siradakiBrans()
        for kart in self.kullanici.kartListesi:
            kartWidget = KartWidget(kart, secileBilir=(kart.getBrans() == siradakiBrans))
            kartWidget.clicked.connect(self.kartSecildi)
            self.kullaniciKartlarLayout.addWidget(kartWidget)
        
        self.kullaniciKartlarLayout.addStretch()
        
        # Bilgisayar kartlarını güncelle
        self.bilgisayarKartlariGuncelle()
    
    def bilgisayarKartlariGuncelle(self):
        """Bilgisayar kartlarını günceller"""
        # Bilgisayar kartlarını temizle
        while self.bilgisayarKartlarLayout.count():
            item = self.bilgisayarKartlarLayout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        if self.bilgisayarKartlariGoster:
            # Bilgisayar kartlarını ekle
            for kart in self.bilgisayar.kartListesi:
                kartWidget = KartWidget(kart, secileBilir=False)
                self.bilgisayarKartlarLayout.addWidget(kartWidget)
            
            self.bilgisayarKartlarLayout.addStretch()
    
    def bilgisayarKartlariToggle(self):
        """Bilgisayar kartlarını göster/gizle"""
        self.bilgisayarKartlariGoster = not self.bilgisayarKartlariGoster
        
        if self.bilgisayarKartlariGoster:
            self.gosterGizleButton.setText("Bilgisayar Kartlarını Gizle")
            self.bilgisayarScroll.setVisible(True)
            self.bilgisayarKartlariGuncelle()
        else:
            self.gosterGizleButton.setText("Bilgisayar Kartlarını Göster")
            self.bilgisayarScroll.setVisible(False)
    
    def kartSecildi(self, kart):
        """Kullanıcı bir kart seçtiğinde çağrılır"""
        if self.oyunBaslamadi:
            return
        
        # Turu oyna
        sonuc = self.oyunYonetici.turOyna(kart)
        
        # Sonucu göster
        self.sonucuGoster(sonuc)
        
        # UI güncelle
        self.kartlariGoster()
        self.bilgiPaneliGuncelle()
        
        # Oyun bitti mi kontrol et
        if self.oyunYonetici.oyunBittiMi():
            self.oyunBittiDialog()
        else:
            self.turBilgiLabel.setText(
                f"Tur {self.oyunYonetici.turNumarasi + 1} | Branş: {self.oyunYonetici.siradakiBrans()}"
            )
    
    def sonucuGoster(self, sonuc):
        """Tur sonucunu gösterir"""
        mesaj = f"<b>Kazanan:</b> {sonuc['kazanan']}<br>"
        mesaj += f"<b>Özellik:</b> {sonuc['secilenOzellik']}<br>"
        mesaj += f"<b>Sizin Performans:</b> {sonuc['kullaniciPerformans']}<br>"
        mesaj += f"<b>Bilgisayar Performans:</b> {sonuc['bilgisayarPerformans']}<br>"
        mesaj += f"<b>Kazanılan Puan:</b> {sonuc['puan']}<br>"
        
        if sonuc.get('bonuslar'):
            mesaj += "<br><b>Bonuslar:</b><br>"
            for bonus in sonuc['bonuslar']:
                mesaj += f"• {bonus}<br>"
        
        if sonuc.get('seviyeAtladi'):
            mesaj += "<br>🎉 <b>Kartınız seviye atladı!</b>"
        
        if 'aciklama' in sonuc:
            mesaj += f"<br><br>{sonuc['aciklama']}"
        
        self.sonucLabel.setText(mesaj)
        
        # Kazanana göre renk
        if "Kullanıcı" in sonuc['kazanan']:
            self.sonucLabel.setStyleSheet("font-size: 13px; padding: 10px; background-color: #c8e6c9; border-radius: 8px;")
        elif "Bilgisayar" in sonuc['kazanan']:
            self.sonucLabel.setStyleSheet("font-size: 13px; padding: 10px; background-color: #ffcdd2; border-radius: 8px;")
        else:
            self.sonucLabel.setStyleSheet("font-size: 13px; padding: 10px; background-color: #fff9c4; border-radius: 8px;")
    
    def bilgiPaneliGuncelle(self):
        """Bilgi panelini günceller"""
        if self.oyunBaslamadi:
            return
        
        # Kullanıcı
        self.kullaniciSkorLabel.setText(f"Kullanıcı Skoru: {self.kullanici.skor}")
        moralText = self.kullanici.getMoralSeviyesi().capitalize()
        self.kullaniciMoralLabel.setText(f"Moral: {moralText} ({self.kullanici.moral})")
        self.kullaniciKalanKartLabel.setText(f"Kalan Kart: {self.kullanici.kalanKartSayisi()}")
        
        # Bilgisayar
        self.bilgisayarSkorLabel.setText(f"Bilgisayar Skoru: {self.bilgisayar.skor}")
        moralText = self.bilgisayar.getMoralSeviyesi().capitalize()
        self.bilgisayarMoralLabel.setText(f"Moral: {moralText} ({self.bilgisayar.moral})")
        self.bilgisayarKalanKartLabel.setText(f"Kalan Kart: {self.bilgisayar.kalanKartSayisi()}")
    
    def oyunBittiDialog(self):
        """Oyun bittiğinde rapor gösterir"""
        rapor = self.istatistik.raporOlustur(self.kullanici, self.bilgisayar)
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Lig Sonu Raporu")
        dialog.setMinimumSize(600, 500)
        
        layout = QVBoxLayout()
        
        raporLabel = QLabel(rapor)
        raporLabel.setStyleSheet("font-family: monospace; font-size: 12px; padding: 10px;")
        raporLabel.setWordWrap(True)
        
        scrollArea = QScrollArea()
        scrollArea.setWidget(raporLabel)
        scrollArea.setWidgetResizable(True)
        
        layout.addWidget(scrollArea)
        
        kapatBtn = QPushButton("Kapat")
        kapatBtn.clicked.connect(dialog.accept)
        layout.addWidget(kapatBtn)
        
        dialog.setLayout(layout)
        dialog.exec_()
        
        # Oyunu sıfırla
        self.baslatButton.setEnabled(True)
        self.oyunBaslamadi = True


def main():
    """Ana program"""
    app = QApplication(sys.argv)
    
    # Uygulama stili
    app.setStyle("Fusion")
    
    pencere = AnaEkran()
    pencere.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
