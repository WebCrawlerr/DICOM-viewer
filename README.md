# DICOM Viewer 3D
## ENG
A desktop application built with Python and PyQt6 for displaying and analyzing 3D medical images from DICOM series (e.g., Computed Tomography scans).
### Features
- **Load DICOM Series**: Select a directory containing DICOM files to reconstruct a 3D volume.
- **3D Visualization**: Interactive 3D rendering of the image series.
- **Navigation**: Rotate, pan, and zoom the 3D model.
- **Volume Clipping**: Cut through the model using interactive clipping planes across X, Y, and Z axes.
- **Window/Level Adjustment**: Modify contrast and brightness to highlight different tissue types.
- **Screenshots**: Capture and save the current camera view.
- **Edit Mode**: Freeze the current frame and draw annotations directly on the image.
### Technologies
- Python
- PyQt6 (GUI)
- pydicom & numpy (Data processing)
- PyVista & VTK (3D Visualization)
### How to run
1. Install dependencies (e.g., `pip install PyQt6 pydicom numpy pyvista pyvistaqt vtk`).
2. Run the application using `python main.py`.
   
-------------------------

## PL
Desktopowa aplikacja napisana w Pythonie i PyQt6 do wyświetlania oraz analizy medycznych obrazów 3D z serii DICOM (np. z tomografii komputerowej).
### Funkcjonalności
- **Wczytywanie serii DICOM**: Wybór folderu z plikami DICOM w celu rekonstrukcji modelu 3D.
- **Wizualizacja 3D**: Interaktywne renderowanie serii obrazów w 3D.
- **Nawigacja**: Możliwość obracania, przesuwania i przybliżania modelu 3D.
- **Płaszczyzny tnące (Clipping)**: Odcinanie fragmentów modelu w osiach X, Y i Z za pomocą interaktywnych płaszczyzn.
- **Filtry (Jasność/Kontrast)**: Zmiana parametrów okna (Window/Level) w celu uwydatnienia różnych tkanek.
- **Zrzuty ekranu**: Zapisywanie aktualnego widoku z kamery do pliku.
- **Tryb edycji**: Zatrzymanie klatki i możliwość odręcznego rysowania (adnotacji) po danym zdjęciu.
### Technologie
- Python
- PyQt6 (Interfejs graficzny)
- pydicom i numpy (Przetwarzanie danych)
- PyVista i VTK (Wizualizacja 3D)
### Uruchomienie
1. Zainstaluj wymagane pakiety (np. `pip install PyQt6 pydicom numpy pyvista pyvistaqt vtk`).
2. Uruchom aplikację poleceniem `python main.py`.
