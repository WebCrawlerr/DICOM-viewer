# dicom_handler.py
import os
import pydicom
import numpy as np

def load_dicom_series(folder_path):
    """
    Wczytuje serię obrazów DICOM z podanego folderu.

    Zadania:
    1. Znajduje wszystkie pliki .dcm w folderze.
    2. Odczytuje je za pomocą pydicom.
    3. Sortuje obrazy na podstawie ich pozycji w przestrzeni (tag ImagePositionPatient).
    4. Konwertuje dane pikseli na Jednostki Hounsfielda (HU) używając RescaleSlope i RescaleIntercept.
    5. Tworzy jeden wolumen 3D (tablicę NumPy) ze wszystkich obrazów.
    6. Zwraca ten wolumen oraz obliczony "spacing" (odstępy między wokselami).
    Zwraca:
        - wolumen 3D (NumPy array)
        - spacing (krotka)
        - liczbę wczytanych plików (int)
    """
    slices = []
    
    # 1. Wczytanie wszystkich plików
    for f in os.listdir(folder_path):
        file_path = os.path.join(folder_path, f)
        if os.path.isfile(file_path):
            try:
                ds = pydicom.dcmread(file_path)
                # Sprawdzamy, czy plik ma dane obrazu
                if 'PixelData' in ds:
                    slices.append(ds)
            except pydicom.errors.InvalidDicomError:
                # Pomijamy pliki, które nie są DICOM
                continue

    if not slices:
        return None, None # Nie znaleziono żadnych plików DICOM

    # 2. Sortowanie plasterków
    # Używamy tagu ImagePositionPatient (Z), aby uzyskać prawidłową kolejność.
    # Jest to bardziej niezawodne niż InstanceNumber.
    try:
        slices.sort(key=lambda s: float(s.ImagePositionPatient[2]))
    except AttributeError:
        # Fallback na InstanceNumber, jeśli ImagePositionPatient brakuje
        try:
            slices.sort(key=lambda s: int(s.InstanceNumber))
        except AttributeError:
            raise Exception("Pliki DICOM nie zawierają tagów InstanceNumber ani ImagePositionPatient. Nie można posortować serii.")


    # 3. Obliczenie spacingu (odstępów między wokselami)
    # Spacing XY bierzemy z pierwszego obrazu
    pixel_spacing = slices[0].PixelSpacing # [RowSpacing, ColSpacing]
    sp_x = float(pixel_spacing[1])
    sp_y = float(pixel_spacing[0])

    # Spacing Z (grubość) obliczamy jako różnicę pozycji dwóch pierwszych plasterków
    if len(slices) > 1:
        sp_z = abs(slices[1].ImagePositionPatient[2] - slices[0].ImagePositionPatient[2])
    else:
        # Jeśli jest tylko jeden obraz, bierzemy SliceThickness
        sp_z = float(slices[0].SliceThickness)
        
    spacing = (sp_x, sp_y, sp_z)

    # 4. Tworzenie wolumenu 3D i konwersja na HU
    image_stack = []
    for s in slices:
        # Pobieramy surowe dane pikseli
        pixel_array = s.pixel_array
        
        # Pobieramy współczynniki do konwersji na HU
        # Stosujemy wartości domyślne, jeśli tagów brakuje
        slope = float(getattr(s, 'RescaleSlope', 1.0))
        intercept = float(getattr(s, 'RescaleIntercept', 0.0))
        
        # Konwersja na HU
        hu_image = (pixel_array * slope) + intercept
        image_stack.append(hu_image)

    # 5. Stworzenie jednej tablicy 3D
    # NumPy układa obrazy w kolejności (Głębokość, Wysokość, Szerokość)
    # co jest formatem (Z, Y, X)
    try:
        volume = np.stack(image_stack, axis=0)
    except ValueError as e:
        raise Exception(f"Nie można utworzyć wolumenu. Obrazy mają różne wymiary! {e}")
        
    return volume.astype(np.int16), spacing, len(slices)