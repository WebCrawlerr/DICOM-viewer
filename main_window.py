# main_window.py
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
    QPushButton, QLabel, QSlider, QFrame,
    QFileDialog, QMessageBox, QCheckBox,
    QStackedWidget
)  
from PyQt6.QtCore import Qt
from viewer_widget import ViewerWidget
from editor_widget import EditorWidget
import dicom_handler

class MainWindow(QMainWindow):
    """
    Główne okno aplikacji.
    Dziedziczy z QMainWindow, co daje nam standardowe elementy okna
    (np. menu, paski stanu, docki).
    """
    def __init__(self):
        super().__init__()

        # --- Podstawowe ustawienia okna ---
        self.setWindowTitle("DICOM Viewer 3D")
        self.setGeometry(100, 100, 1200, 800)  # (x, y, szerokość, wysokość)

        # --- Główny widget i układ ---
        # QMainWindow musi mieć centralny widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Główny układ horyzontalny (poziomy)
        # Podzieli okno na panel sterowania (lewo) i scenę 3D (prawo)
        self.main_layout = QHBoxLayout(central_widget)

        # --- Tworzenie i dodawanie panelu sterowania ---
        # Używamy QFrame dla ładniejszego oddzielenia wizualnego
        control_panel_frame = QFrame()
        control_panel_frame.setFrameShape(QFrame.Shape.StyledPanel)
        control_panel_frame.setMaximumWidth(250) # Ograniczamy szerokość panelu
        
        # Układ wertykalny (pionowy) dla samego panelu sterowania
        self.control_layout = QVBoxLayout(control_panel_frame)
        self.setup_control_panel() # Funkcja pomocnicza do tworzenia kontrolek
        
        # Dodajemy panel sterowania do głównego układu
        self.main_layout.addWidget(control_panel_frame)

        # --- LOGIKA PRZEŁĄCZANIA WIDOKÓW (NOWY KOD FAZA 5) ---
        
        # 1. Stwórz QStackedWidget, który będzie zarządzał widokami
        self.stacked_widget = QStackedWidget()

        # 2. Stwórz oba widgety (3D i 2D)
        self.viewer_widget = ViewerWidget()
        self.editor_widget = EditorWidget()

        # 3. Dodaj oba widgety do "stosu"
        self.stacked_widget.addWidget(self.viewer_widget) # Indeks 0
        self.stacked_widget.addWidget(self.editor_widget) # Indeks 1

        # 4. Dodaj QStackedWidget do głównego layoutu
        self.main_layout.addWidget(self.stacked_widget, 1) # (1) = rozciągnij

        # 5. Zmienna przechowująca stan
        self.is_edit_mode = False

        # --- Podłączenie sygnałów (NOWY KOD) ---
        self.btn_load.clicked.connect(self.on_load_folder)
        # Łączymy sygnał zmiany wartości obu suwaków
        # z jedną funkcją (slotem)
        self.slider_level.valueChanged.connect(self.on_wl_changed)
        self.slider_window.valueChanged.connect(self.on_wl_changed)

        # --- PODŁĄCZENIE SYGNAŁÓW (NOWY KOD FAZA 3.5) ---
        # Łączymy wszystkie nowe widgety z jedną funkcją (slotem)
        self.check_clip_x.toggled.connect(self.on_clip_changed)
        self.slider_clip_x.valueChanged.connect(self.on_clip_changed)
        
        self.check_clip_y.toggled.connect(self.on_clip_changed)
        self.slider_clip_y.valueChanged.connect(self.on_clip_changed)

        self.check_clip_z.toggled.connect(self.on_clip_changed)
        self.slider_clip_z.valueChanged.connect(self.on_clip_changed)

        # --- PODŁĄCZENIE SYGNAŁÓW (NOWY KOD FAZA 4) ---
        # Podłączamy przycisk screenshotu do nowego slotu
        self.btn_screenshot.clicked.connect(self.on_screenshot)

        # Podłączamy przycisk trybu edycji do nowej funkcji przełączającej
        self.btn_edit_mode.clicked.connect(self.on_toggle_edit_mode)

        # Podłączamy nowy przycisk zapisu edycji
        self.btn_save_edit.clicked.connect(self.on_save_edit) # <-- NOWY KOD


    def setup_control_panel(self):
        """
        Tworzy wszystkie kontrolki (przyciski, suwaki) i dodaje je
        do układu panelu sterowania.
        """
        
        # --- Przyciski ---
        self.btn_load = QPushButton("Wybierz folder")
        self.btn_screenshot = QPushButton("Zrób screenshot")
        self.btn_edit_mode = QPushButton("Tryb edycji")

        # --- NOWY KOD (FAZA 5 - ZAPIS) ---
        # Dodajemy nowy przycisk do zapisywania edytowanego obrazu
        self.btn_save_edit = QPushButton("Zapisz edycję")

        # --- Suwaki (Level/Window) ---
        self.lbl_level = QLabel("Jasność (Level): 0")
        self.slider_level = QSlider(Qt.Orientation.Horizontal)

        self.lbl_window = QLabel("Kontrast (Window): 1")
        self.slider_window = QSlider(Qt.Orientation.Horizontal)

        # --- Dodawanie widgetów do układu panelu ---
        self.control_layout.addWidget(self.btn_load)
        self.control_layout.addWidget(self.btn_screenshot)
        self.control_layout.addWidget(self.btn_edit_mode)
        self.control_layout.addWidget(self.btn_save_edit)
        self.control_layout.addWidget(self.slider_window)
        
        # Dodajemy linię oddzielającą
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        self.control_layout.addWidget(separator)

        self.control_layout.addWidget(self.lbl_level)
        self.control_layout.addWidget(self.slider_level)
        self.control_layout.addWidget(self.lbl_window)
        self.control_layout.addWidget(self.slider_window)

        # --- NOWY KOD (FAZA 3.5) ---
        # Dodajemy nowy separator dla sekcji przekrojów
        clip_separator = QFrame()
        clip_separator.setFrameShape(QFrame.Shape.HLine)
        clip_separator.setFrameShadow(QFrame.Shadow.Sunken)
        self.control_layout.addWidget(clip_separator)

        # Widgety dla osi X
        self.check_clip_x = QCheckBox("Przekrój X")
        self.slider_clip_x = QSlider(Qt.Orientation.Horizontal)
        self.control_layout.addWidget(self.check_clip_x)
        self.control_layout.addWidget(self.slider_clip_x)

        # Widgety dla osi Y
        self.check_clip_y = QCheckBox("Przekrój Y")
        self.slider_clip_y = QSlider(Qt.Orientation.Horizontal)
        self.control_layout.addWidget(self.check_clip_y)
        self.control_layout.addWidget(self.slider_clip_y)
        
        # Widgety dla osi Z
        self.check_clip_z = QCheckBox("Przekrój Z")
        self.slider_clip_z = QSlider(Qt.Orientation.Horizontal)
        self.control_layout.addWidget(self.check_clip_z)
        self.control_layout.addWidget(self.slider_clip_z)
        
        # "Rozpychacz" - pcha wszystkie kontrolki do góry
        self.control_layout.addStretch()

        # --- Ustawienie stanu początkowego (ZAKTUALIZOWANE) ---
        self.slider_window.setEnabled(False)
        self.check_clip_x.setEnabled(False)
        self.slider_clip_x.setEnabled(False)
        self.check_clip_y.setEnabled(False)
        self.slider_clip_y.setEnabled(False)
        self.check_clip_z.setEnabled(False)
        self.slider_clip_z.setEnabled(False)
        # Ukrywamy przycisk zapisu edycji na starcie
        self.btn_save_edit.setVisible(False) # <-- NOWY KOD
        
        # --- KONIEC NOWEGO KODU ---

        # "Rozpychacz" - pcha wszystkie kontrolki do góry
        self.control_layout.addStretch()

        # --- Ustawienie stanu początkowego (zgodnie z planem) ---
        # Tylko przycisk ładowania jest aktywny na starcie
        self.btn_screenshot.setEnabled(False)
        self.btn_edit_mode.setEnabled(False)
        self.slider_level.setEnabled(False)
        self.slider_window.setEnabled(False)


# --- NOWA FUNKCJA ---
    def on_load_folder(self):
        """
        Wywoływana po kliknięciu przycisku "Wybierz folder".
        
        Otwiera okno dialogowe wyboru folderu, a następnie próbuje
        załadować serię DICOM za pomocą dicom_handlera. Jeśli się uda,
        przekazuje dane do widgetu 3D i aktywuje resztę kontrolek.
        """
        # Otwórz dialog wyboru folderu
        folder_path = QFileDialog.getExistingDirectory(
            self, 
            "Wybierz folder z serią DICOM",
            "."  # Domyślny folder startowy
        )
        
        if folder_path:  # Jeśli użytkownik wybrał folder (a nie anulował)
            try:
                # Odbieramy teraz 3 wartości, w tym 'num_slices'
                volume, spacing, num_slices = dicom_handler.load_dicom_series(folder_path) # <-- ZMIANA
                
                if volume is None or num_slices == 0:
                    raise Exception("Nie znaleziono prawidłowych plików DICOM w tym folderze.")

                # --- NOWA SEKCJA DEBUGOWANIA ---
                print("--- DEBUG: Ładowanie serii DICOM ---")
                print(f"  [OK] Pomyślnie wczytano serię.")
                print(f"  [INFO] Folder: {folder_path}")
                print(f"  [INFO] Wczytano plików (plastrów): {num_slices}")
                print(f"  [INFO] Wymiary wolumenu (Z,Y,X): {volume.shape}")
                print(f"  [INFO] Spacing (X,Y,Z): {spacing}")
                print("-----------------------------------")
                # --- KONIEC SEKCJI DEBUGOWANIA ---

                # --- NOWY KOD (FAZA 3) ---
                # Ustawienie zakresów i wartości początkowych dla suwaków
                
                # Pobieramy minimalną i maksymalną wartość HU z wolumenu
                self.data_min = int(volume.min())
                self.data_max = int(volume.max())
                
                # 1. Ustawiamy zakres suwaka "Jasność (Level)"
                # Może on przyjmować wartości z całego zakresu danych
                self.slider_level.setRange(self.data_min, self.data_max)
                
                # 2. Ustawiamy zakres suwaka "Kontrast (Window)"
                # Sensowny zakres to od 1 (maksymalny kontrast)
                # do pełnej szerokości zakresu danych
                self.slider_window.setRange(1, self.data_max - self.data_min)

                # 3. Ustawiamy domyślne wartości
                # Ustawmy domyślną wartość na środek zakresu
                initial_level = int((self.data_max + self.data_min) / 2)
                initial_window = int(self.data_max - self.data_min)
                
                # Ustawiamy suwaki na te wartości
                # To automatycznie wywoła on_wl_changed()
                self.slider_level.setValue(initial_level)
                self.slider_window.setValue(initial_window)
                # --- KONIEC NOWEGO KODU (FAZA 3) ---

                # Funkcja update_volume() zwróci teraz granice (bounds)
                # wczytanych danych, abyśmy mogli ustawić zakresy suwaków
                data_bounds = self.viewer_widget.update_volume(volume, spacing)
                # --- NOWY KOD (FAZA 3.5) ---
                # Ustawiamy zakresy suwaków przekrojów na podstawie
                # granic wczytanego modelu (xmin, xmax, ymin, ymax, zmin, zmax)
                self.slider_clip_x.setRange(int(data_bounds[0]), int(data_bounds[1]))
                self.slider_clip_y.setRange(int(data_bounds[2]), int(data_bounds[3]))
                self.slider_clip_z.setRange(int(data_bounds[4]), int(data_bounds[5]))
                
                # Ustawiamy domyślną wartość suwaków (np. na środek)
                self.slider_clip_x.setValue(int((data_bounds[0] + data_bounds[1]) / 2))
                self.slider_clip_y.setValue(int((data_bounds[2] + data_bounds[3]) / 2))
                self.slider_clip_z.setValue(int((data_bounds[4] + data_bounds[5]) / 2))

                # Aktywujemy nowe widgety
                self.check_clip_x.setEnabled(True)
                self.slider_clip_x.setEnabled(True)
                self.check_clip_y.setEnabled(True)
                self.slider_clip_y.setEnabled(True)
                self.check_clip_z.setEnabled(True)
                self.slider_clip_z.setEnabled(True)
                # --- KONIEC NOWEGO KODU ---

                # Przekaż dane do widgetu 3D
                self.viewer_widget.update_volume(volume, spacing)
                
                # Aktywuj kontrolki
                self.btn_screenshot.setEnabled(True)
                self.btn_edit_mode.setEnabled(True)
                self.slider_level.setEnabled(True)
                self.slider_window.setEnabled(True)
                self.slider_window.setEnabled(True)
                
            except Exception as e:
                print(f"--- DEBUG: BŁĄD ŁADOWANIA ---")
                print(f"  [ERROR] {e}")
                print("-----------------------------")
                QMessageBox.critical(
                    self, 
                    "Błąd ładowania", 
                    f"Wystąpił błąd podczas wczytywania serii DICOM:\n{e}"
                )

    # --- NOWA FUNKCJA (FAZA 3) ---
    def on_wl_changed(self):
        """
        Slot wywoływany przy każdej zmianie wartości suwaków
        Level (Jasność) lub Window (Kontrast).
        """
        # Sprawdzamy, czy dane są już załadowane
        # (technicznie nie jest to konieczne, bo suwaki są wyłączone,
        # ale to dobra praktyka)
        if self.viewer_widget.volume_actor:
            
            # Pobieramy aktualne wartości z suwaków
            level_val = self.slider_level.value()
            window_val = self.slider_window.value()
            
            # Aktualizujemy etykiety, aby pokazywały aktualne wartości
            self.lbl_level.setText(f"Jasność (Level): {level_val}")
            self.lbl_window.setText(f"Kontrast (Window): {window_val}")
            
            # Przekazujemy wartości do widgetu 3D,
            # aby zaktualizował renderowanie
            self.viewer_widget.set_window_level(window_val, level_val)

    # --- NOWA FUNKCJA (FAZA 3.5) ---
    def on_clip_changed(self):
        """
        Slot wywoływany przy zmianie dowolnego checkboxa
        lub suwaka przekroju.
        Zbiera stan wszystkich 6 widgetów i przekazuje
        do viewer_widget.
        """
        if not self.viewer_widget.volume_actor:
            return # Nie rób nic, jeśli dane nie są wczytane

        # Przekaż aktualny stan wszystkich kontrolek przekroju
        self.viewer_widget.update_clipping(
            enable_x=self.check_clip_x.isChecked(),
            pos_x=self.slider_clip_x.value(),
            
            enable_y=self.check_clip_y.isChecked(),
            pos_y=self.slider_clip_y.value(),
            
            enable_z=self.check_clip_z.isChecked(),
            pos_z=self.slider_clip_z.value()
        )

    # --- NOWA FUNKCJA (FAZA 4) ---
    def on_screenshot(self):
        """
        Slot wywoływany po kliknięciu "Zrób screenshot".
        Otwiera okno dialogowe zapisu pliku.
        """
        # Sprawdzamy, czy dane są załadowane (przycisk powinien
        # być nieaktywny, ale to dodatkowe zabezpieczenie)
        if not self.viewer_widget.volume_actor:
            return

        # Otwieramy okno dialogowe "Zapisz jako..."
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Zapisz screenshot",  # Tytuł okna
            "screenshot.png",     # Sugerowana domyślna nazwa pliku
            "Obrazy PNG (*.png);;Obrazy JPEG (*.jpg *.jpeg)" # Filtry plików
        )

        # Jeśli użytkownik wybrał ścieżkę (a nie anulował)
        if file_path:
            try:
                # Wywołujemy funkcję z widgetu 3D
                self.viewer_widget.take_screenshot(file_path)
                print(f"[DEBUG] Zapisano screenshot w: {file_path}")
            except Exception as e:
                QMessageBox.critical(
                    self, 
                    "Błąd zapisu", 
                    f"Nie można zapisać zrzutu ekranu:\n{e}"
                )

    # --- NOWA FUNKCJA (FAZA 5) ---
    def on_toggle_edit_mode(self):
        """
        Slot wywoływany przez przycisk "Tryb edycji" / "Zakończ edycję".
        Przełącza widok między plotterem 3D a edytorem 2D.
        """
        # Sprawdzamy, czy dane są w ogóle wczytane
        if not self.viewer_widget.volume_actor:
            return

        if self.is_edit_mode:
            # --- Przełączanie Z 2D (Edytor) NA 3D (Viewer) ---
            
            # 1. Pokaż widget 3D
            self.stacked_widget.setCurrentWidget(self.viewer_widget)
            
            # 2. Zmień tekst przycisku
            self.btn_edit_mode.setText("Tryb edycji")
            
            # 3. Odblokuj inne kontrolki
            self.set_controls_enabled(True)

            # 4. Ukryj przycisk zapisu edycji
            self.btn_save_edit.setVisible(False) # <-- NOWY KOD
            
            # 4. Zaktualizuj stan
            self.is_edit_mode = False
            
        else:
            # --- Przełączanie Z 3D (Viewer) NA 2D (Edytor) ---
            
            # 1. Zrób "zrzut ekranu" widgetu 3D do pamięci (jako QPixmap)
            pixmap = self.viewer_widget.get_pixmap()
            
            # 2. Przekaż ten obraz do edytora 2D
            self.editor_widget.set_image(pixmap)
            
            # 3. Pokaż widget 2D
            self.stacked_widget.setCurrentWidget(self.editor_widget)

            # 4. Zmień tekst przycisku
            self.btn_edit_mode.setText("Zakończ edycję")
            
            # 5. Zablokuj inne kontrolki
            self.set_controls_enabled(False)
            
            # 6. Pokaż przycisk zapisu edycji
            self.btn_save_edit.setVisible(True) # <-- NOWY KOD

            self.is_edit_mode = True

    # --- NOWA FUNKCJA POMOCNICZA (FAZA 5) ---
    def set_controls_enabled(self, enabled: bool):
        """
        Włącza lub wyłącza wszystkie kontrolki panelu bocznego,
        oprócz samego przycisku "Tryb edycji".
        """
        self.btn_load.setEnabled(enabled)
        self.btn_screenshot.setEnabled(enabled)
        
        self.slider_level.setEnabled(enabled)
        self.slider_window.setEnabled(enabled)
        
        self.check_clip_x.setEnabled(enabled)
        self.slider_clip_x.setEnabled(enabled)
        self.check_clip_y.setEnabled(enabled)
        self.slider_clip_y.setEnabled(enabled)
        self.check_clip_z.setEnabled(enabled)
        self.slider_clip_z.setEnabled(enabled)

    # --- NOWA FUNKCJA (FAZA 5 - ZAPIS) ---
    def on_save_edit(self):
        """
        Slot wywoływany przez "Zapisz edycję".
        Otwiera okno dialogowe i zapisuje zawartość edytora 2D.
        """
        # Otwieramy okno dialogowe "Zapisz jako..."
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Zapisz edytowany obraz",
            "edycja.png",
            "Obrazy PNG (*.png);;Obrazy JPEG (*.jpg *.jpeg)"
        )

        if file_path:
            try:
                # Wywołujemy nową funkcję zapisu z edytora
                self.editor_widget.save_image(file_path)
                print(f"[DEBUG] Zapisano edytowany obraz w: {file_path}")
            except Exception as e:
                QMessageBox.critical(
                    self, 
                    "Błąd zapisu", 
                    f"Nie można zapisać edytowanego obrazu:\n{e}"
                )
