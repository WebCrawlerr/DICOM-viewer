# viewer_widget.py
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from pyvistaqt import QtInteractor # Kluczowy import!
import pyvista as pv
import vtk
from PyQt6.QtGui import QPixmap, QImage

class ViewerWidget(QWidget):
    """
    Widget opakowujący scenę 3D PyVista (QtInteractor).
    Dziedziczy z QWidget, dzięki czemu można go traktować
    jak każdy inny element interfejsu PyQt.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 1. Stwórz layout (na razie bez rodzica)
        self.layout = QVBoxLayout()
        # Usuwamy marginesy, aby plotter wypełnił cały widget
        self.layout.setContentsMargins(0, 0, 0, 0) 

        # 2. Stwórz QtInteractor (plotter) - również bez rodzica.
        #    Layout zajmie się jego "rodzicielstwem".
        self.plotter = QtInteractor()
        self.plotter.set_background('black')
        
        # 3. Dodaj plotter DO layoutu
        self.layout.addWidget(self.plotter)
        
        # 4. Ustaw ten layout jako główny layout DLA TEGO 
        #    widgetu (ViewerWidget).
        self.setLayout(self.layout)

        # Przechowujemy referencję do aktora wolumenu,
        # aby móc nim manipulować (np. zmieniać kontrast)
        self.volume_actor = None

        # --- NOWY KOD (FAZA 3.5) ---
        # Tworzymy obiekty płaszczyzn tnących
        # Będziemy nimi manipulować (przesuwać, włączać/wyłączać)
        
        # Płaszczyzna X (normalna wskazuje w kierunku +X)
        self.clip_plane_x = vtk.vtkPlane()
        self.clip_plane_x.SetNormal(1, 0, 0)
        
        # Płaszczyzna Y (normalna wskazuje w kierunku +Y)
        self.clip_plane_y = vtk.vtkPlane()
        self.clip_plane_y.SetNormal(0, 1, 0)

        # Płaszczyzna Z (normalna wskazuje w kierunku +Z)
        self.clip_plane_z = vtk.vtkPlane()
        self.clip_plane_z.SetNormal(0, 0, 1)
        # --- KONIEC NOWEGO KODU ---

    # --- NOWA FUNKCJA ---
    def update_volume(self, volume_data, spacing):
        """
        Czyści scenę i renderuje nowy wolumen 3D.
        
        Argumenty:
            volume_data (np.ndarray): Tablica 3D (Z, Y, X) z danymi wokseli.
            spacing (tuple): Krotka (sp_x, sp_y, sp_z) definiująca rozmiar woksela.
        """
        # 1. Wyczyść poprzednią scenę (jeśli coś na niej było)
        self.plotter.clear_actors()

        # 2. Utwórz obiekt siatki PyVista (UniformGrid)
        # PyVista domyślnie oczekuje wymiarów (X, Y, Z)
        # Nasze dane to (Z, Y, X), więc musimy odwrócić kolejność shape
        shape = volume_data.shape # (Z, Y, X)
        grid = pv.ImageData()
        
        # Ustawiamy wymiary siatki (X, Y, Z)
        grid.dimensions = (shape[2], shape[1], shape[0])
        # Ustawiamy spacing (X, Y, Z)
        grid.spacing = (spacing[0], spacing[1], spacing[2])
        # Ustawiamy punkt początkowy
        grid.origin = (0, 0, 0)
        
        # 3. Dodaj dane skalarne do siatki
        # Musimy spłaszczyć tablicę NumPy w kolejności 'C', 
        # aby pasowała do struktury siatki (Z zmienia się najwolniej)
        grid.point_data["scalars"] = volume_data.flatten(order="C")

        # 4. Dodaj wolumen do renderera
        # 'bone' to dobra domyślna mapa kolorów dla CT
        # 'linear' to dobra domyślna mapa przezroczystości
        self.volume_actor = self.plotter.add_volume(
            grid, 
            cmap='bone', 
            opacity='linear'
        )

        # --- NOWY KOD (FAZA 3.5) ---
        # Usuwamy wszystkie płaszczyzny tnące z mappera
        # na wypadek, gdyby to było ponowne wczytanie danych
        self.volume_actor.mapper.RemoveAllClippingPlanes()
        
        # Zresetuj kamerę, aby objąć cały wolumen
        self.plotter.reset_camera()

        return grid.bounds


    def set_window_level(self, window: int, level: int):
        """
        Aktualizuje parametry renderowania wolumenu (Window/Level).
        
        Ta funkcja jest wywoływana przez suwaki z main_window.
        
        Argumenty:
            window (int): Szerokość okna (Kontrast). Im mniejsza
                          wartość, tym wyższy kontrast.
            level (int):  Środek okna (Jasność). Definiuje,
                          która wartość HU jest "pośrodku" skali szarości.
        """
        # Sprawdzamy, czy aktor wolumenu (model 3D) został już utworzony
        if self.volume_actor:
            
            # 1. Obliczamy minimalny i maksymalny próg widoczności
            min_val = level - (window / 2.0)
            max_val = level + (window / 2.0)
            
            # 2. Ustawiamy zakres skalara na mapperze aktora
            # To jest kluczowa linia: PyVista (i VTK pod spodem)
            # automatycznie użyje tego zakresu do rozciągnięcia
            # zarówno mapy kolorów (cmap='bone') jak i
            # domyślnej mapy przezroczystości (opacity='linear'),
            # którą ustawiliśmy w 'update_volume'.
            self.volume_actor.mapper.scalar_range = (min_val, max_val)

    # --- NOWA FUNKCJA (FAZA 3.5) ---
    def update_clipping(self, enable_x, pos_x, enable_y, pos_y, enable_z, pos_z):
        """
        Aktualizuje wszystkie płaszczyzny tnące na podstawie
        danych z GUI.
        """
        if not self.volume_actor:
            return

        mapper = self.volume_actor.mapper

        # 1. Wyczyść WSZYSTKIE istniejące płaszczyzny tnące
        mapper.RemoveAllClippingPlanes()

        # 2. Ustaw nowe pozycje dla obiektów płaszczyzn
        # (to robimy zawsze, niezależnie czy są aktywne)
        self.clip_plane_x.SetOrigin(pos_x, 0, 0)
        self.clip_plane_y.SetOrigin(0, pos_y, 0)
        self.clip_plane_z.SetOrigin(0, 0, pos_z)

        # 3. Dodaj z powrotem TYLKO te płaszczyzny, które są włączone
        if enable_x:
            mapper.AddClippingPlane(self.clip_plane_x)
            
        if enable_y:
            mapper.AddClippingPlane(self.clip_plane_y)
            
        if enable_z:  # <-- POPRAWKA: tu było 'enable_y'
            mapper.AddClippingPlane(self.clip_plane_z)

        # 4. Wymuś ponowne renderowanie sceny
        self.plotter.render()

    # --- NOWA FUNKCJA (FAZA 4) ---
    def take_screenshot(self, filename: str):
        """
        Zapisuje aktualny widok plottera do pliku obrazu.
        
        Argumenty:
            filename (str): Ścieżka do zapisu pliku.
        """
        # PyVista automatycznie wykryje format pliku
        # na podstawie rozszerzenia (np. .png, .jpg)
        self.plotter.screenshot(filename)

    # --- ZAKTUALIZOWANA FUNKCJA (FAZA 5) ---
    def get_pixmap(self) -> QPixmap:
        """
        Pobiera aktualny widok plottera jako QPixmap.
        
        Używa 'screenshot(filename=None)', aby uzyskać tablicę NumPy
        z bufora renderowania, co jest bardziej niezawodne niż .grab().
        """
        # 1. Zrób zrzut ekranu do pamięci (zwraca tablicę NumPy)
        # Wymiary tablicy to (wysokość, szerokość, 3 kanały RGB)
        image_array = self.plotter.screenshot(filename=None)
        
        if image_array is None:
            # Zabezpieczenie na wypadek, gdyby screenshot się nie udał
            return QPixmap() # Zwróć pustą pixmapę

        # 2. Pobierz wymiary i dane
        height, width, channels = image_array.shape
        
        # 3. Oblicz liczbę bajtów w jednym wierszu
        bytes_per_line = channels * width
        
        # 4. Stwórz QImage z tablicy NumPy
        # Używamy formatu RGB888, ponieważ screenshot zwraca 3 kanały
        q_image = QImage(
            image_array.tobytes(),  # Wskaźnik do bufora danych
            width,
            height,
            bytes_per_line,
            QImage.Format.Format_RGB888
        )
        
        # 5. Zwróć QPixmap z QImage
        # Kopiujemy obraz, aby uniknąć problemów z pamięcią,
        # gdy tablica 'image_array' przestanie istnieć
        return QPixmap.fromImage(q_image.copy())
