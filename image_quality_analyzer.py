import numpy as np
import cv2
import matplotlib.pyplot as plt
import requests
from io import BytesIO
from typing import Tuple, Dict


def download_image(url: str) -> np.ndarray:
    """
    Pobiera zdalne zdjęcie z podanego URL.
    
    Args:
        url: Link do zdjęcia
        
    Returns:
        Obraz w formacie numpy array (BGR)
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        image_array = np.asarray(bytearray(response.content), dtype=np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        
        if image is None:
            raise ValueError("Nie można zdekodować obrazu")
            
        return image
    except Exception as e:
        raise Exception(f"Błąd podczas pobierania obrazu: {str(e)}")


def calculate_histograms(image: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Oblicza histogramy dla całego obrazu oraz dla każdego kanału RGB.
    
    Args:
        image: Obraz w formacie BGR
        
    Returns:
        Tuple zawierający histogramy: (ogólny, czerwony, zielony, niebieski)
    """
    # Konwersja BGR na RGB
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # Histogram dla całego obrazu (w skali szarości)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    hist_overall = cv2.calcHist([gray], [0], None, [256], [0, 256])
    
    # Histogramy dla poszczególnych kanałów
    hist_red = cv2.calcHist([image_rgb], [0], None, [256], [0, 256])
    hist_green = cv2.calcHist([image_rgb], [1], None, [256], [0, 256])
    hist_blue = cv2.calcHist([image_rgb], [2], None, [256], [0, 256])
    
    return hist_overall, hist_red, hist_green, hist_blue


def analyze_image_quality(hist_overall: np.ndarray, hist_red: np.ndarray, 
                          hist_green: np.ndarray, hist_blue: np.ndarray) -> Dict:
    """
    Analizuje jakość obrazu na podstawie histogramów.
    
    Kryteria oceny:
    1. Kontrast - rozproszenie wartości w histogramie
    2. Ekspozycja - rozkład tonów (niedoświetlenie/prześwietlenie)
    3. Wykorzystanie pełnej skali tonalnej
    4. Balans kolorów
    
    Args:
        hist_overall: Histogram ogólny (skala szarości)
        hist_red: Histogram kanału czerwonego
        hist_green: Histogram kanału zielonego
        hist_blue: Histogram kanału niebieskiego
        
    Returns:
        Słownik z wynikami analizy i oceną jakości
    """
    results = {}
    
    # 1. KONTRAST - odchylenie standardowe histogramu
    # Dobry kontrast = szeroki rozrzut wartości
    hist_normalized = hist_overall.flatten() / hist_overall.sum()
    bins = np.arange(256)
    mean_value = np.sum(bins * hist_normalized)
    std_dev = np.sqrt(np.sum(hist_normalized * (bins - mean_value) ** 2))
    
    contrast_score = min(std_dev / 73.0, 1.0) * 100  # 73 to optymalna wartość
    results['contrast_score'] = contrast_score
    results['std_deviation'] = std_dev
    
    if contrast_score >= 80:
        results['contrast_quality'] = "Doskonały"
    elif contrast_score >= 60:
        results['contrast_quality'] = "Dobry"
    elif contrast_score >= 40:
        results['contrast_quality'] = "Średni"
    else:
        results['contrast_quality'] = "Słaby"
    
    # 2. EKSPOZYCJA - analiza rozkładu tonów
    total_pixels = hist_overall.sum()
    shadows = hist_overall[:85].sum() / total_pixels * 100  # Cienie (0-85)
    midtones = hist_overall[85:170].sum() / total_pixels * 100  # Półtony (85-170)
    highlights = hist_overall[170:].sum() / total_pixels * 100  # Światła (170-255)
    
    results['shadows_percent'] = shadows
    results['midtones_percent'] = midtones
    results['highlights_percent'] = highlights
    
    # Ocena ekspozycji
    if highlights > 30:
        results['exposure_quality'] = "Prześwietlone"
        exposure_score = max(0, 100 - (highlights - 30) * 2)
    elif shadows > 40:
        results['exposure_quality'] = "Niedoświetlone"
        exposure_score = max(0, 100 - (shadows - 40) * 2)
    else:
        results['exposure_quality'] = "Prawidłowe"
        exposure_score = 100 - abs(midtones - 50) * 1.5
    
    results['exposure_score'] = exposure_score
    
    # 3. WYKORZYSTANIE PEŁNEJ SKALI TONALNEJ
    # Sprawdź czy histogram wykorzystuje pełny zakres 0-255
    hist_flat = hist_overall.flatten()
    first_nonzero = np.argmax(hist_flat > 0)
    last_nonzero = 255 - np.argmax(hist_flat[::-1] > 0)
    tonal_range = last_nonzero - first_nonzero
    
    tonal_range_score = (tonal_range / 255.0) * 100
    results['tonal_range'] = tonal_range
    results['tonal_range_score'] = tonal_range_score
    
    if tonal_range_score >= 80:
        results['tonal_range_quality'] = "Doskonałe"
    elif tonal_range_score >= 60:
        results['tonal_range_quality'] = "Dobre"
    elif tonal_range_score >= 40:
        results['tonal_range_quality'] = "Średnie"
    else:
        results['tonal_range_quality'] = "Słabe"
    
    # 4. BALANS KOLORÓW
    # Porównaj rozkład kanałów RGB
    mean_red = np.sum(np.arange(256) * (hist_red.flatten() / hist_red.sum()))
    mean_green = np.sum(np.arange(256) * (hist_green.flatten() / hist_green.sum()))
    mean_blue = np.sum(np.arange(256) * (hist_blue.flatten() / hist_blue.sum()))
    
    color_diff = max(abs(mean_red - mean_green), 
                     abs(mean_green - mean_blue), 
                     abs(mean_red - mean_blue))
    
    color_balance_score = max(0, 100 - color_diff * 0.5)
    results['color_balance_score'] = color_balance_score
    results['mean_red'] = mean_red
    results['mean_green'] = mean_green
    results['mean_blue'] = mean_blue
    
    if color_balance_score >= 85:
        results['color_balance_quality'] = "Doskonały"
    elif color_balance_score >= 70:
        results['color_balance_quality'] = "Dobry"
    elif color_balance_score >= 50:
        results['color_balance_quality'] = "Średni"
    else:
        results['color_balance_quality'] = "Słaby - dominacja kolorowa"
    
    # 5. CLIPPING - sprawdź obcięcie tonów (za dużo pikseli w skrajnych wartościach)
    clipping_threshold = total_pixels * 0.01  # 1% pikseli
    clipping_blacks = hist_overall[0] > clipping_threshold
    clipping_whites = hist_overall[255] > clipping_threshold
    
    results['clipping_blacks'] = clipping_blacks
    results['clipping_whites'] = clipping_whites
    
    if clipping_blacks and clipping_whites:
        results['clipping_warning'] = "OSTRZEŻENIE: Obcięcie czerni i bieli"
    elif clipping_blacks:
        results['clipping_warning'] = "OSTRZEŻENIE: Obcięcie czerni"
    elif clipping_whites:
        results['clipping_warning'] = "OSTRZEŻENIE: Obcięcie bieli"
    else:
        results['clipping_warning'] = "Brak obcięcia tonów"
    
    # OCENA OGÓLNA
    overall_score = (
        contrast_score * 0.3 +
        exposure_score * 0.3 +
        tonal_range_score * 0.2 +
        color_balance_score * 0.2
    )
    
    results['overall_score'] = overall_score
    
    if overall_score >= 85:
        results['overall_quality'] = "Doskonała"
    elif overall_score >= 70:
        results['overall_quality'] = "Dobra"
    elif overall_score >= 50:
        results['overall_quality'] = "Średnia"
    else:
        results['overall_quality'] = "Słaba"
    
    return results


def display_histograms(image: np.ndarray, hist_overall: np.ndarray, 
                       hist_red: np.ndarray, hist_green: np.ndarray, 
                       hist_blue: np.ndarray, results: Dict):
    """
    Wyświetla obraz, histogramy oraz wyniki analizy.
    
    Args:
        image: Obraz w formacie BGR
        hist_overall: Histogram ogólny
        hist_red: Histogram kanału czerwonego
        hist_green: Histogram kanału zielonego
        hist_blue: Histogram kanału niebieskiego
        results: Wyniki analizy jakości
    """
    fig = plt.figure(figsize=(16, 10))
    
    # Konwersja BGR na RGB dla wyświetlenia
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # 1. Oryginalny obraz
    plt.subplot(2, 3, 1)
    plt.imshow(image_rgb)
    plt.title('Oryginalny obraz', fontsize=12, fontweight='bold')
    plt.axis('off')
    
    # 2. Histogram ogólny (skala szarości)
    plt.subplot(2, 3, 2)
    plt.plot(hist_overall, color='black', linewidth=1.5)
    plt.title('Histogram ogólny (skala szarości)', fontsize=12, fontweight='bold')
    plt.xlabel('Wartość piksela (0-255)')
    plt.ylabel('Liczba pikseli')
    plt.xlim([0, 256])
    plt.grid(alpha=0.3)
    
    # 3. Histogramy RGB razem
    plt.subplot(2, 3, 3)
    plt.plot(hist_red, color='red', alpha=0.7, linewidth=1.5, label='Czerwony')
    plt.plot(hist_green, color='green', alpha=0.7, linewidth=1.5, label='Zielony')
    plt.plot(hist_blue, color='blue', alpha=0.7, linewidth=1.5, label='Niebieski')
    plt.title('Histogramy RGB (nałożone)', fontsize=12, fontweight='bold')
    plt.xlabel('Wartość piksela (0-255)')
    plt.ylabel('Liczba pikseli')
    plt.xlim([0, 256])
    plt.legend()
    plt.grid(alpha=0.3)
    
    # 4. Histogram kanału czerwonego
    plt.subplot(2, 3, 4)
    plt.fill_between(range(256), hist_red.flatten(), color='red', alpha=0.6)
    plt.title('Kanał czerwony (R)', fontsize=12, fontweight='bold')
    plt.xlabel('Wartość piksela (0-255)')
    plt.ylabel('Liczba pikseli')
    plt.xlim([0, 256])
    plt.grid(alpha=0.3)
    
    # 5. Histogram kanału zielonego
    plt.subplot(2, 3, 5)
    plt.fill_between(range(256), hist_green.flatten(), color='green', alpha=0.6)
    plt.title('Kanał zielony (G)', fontsize=12, fontweight='bold')
    plt.xlabel('Wartość piksela (0-255)')
    plt.ylabel('Liczba pikseli')
    plt.xlim([0, 256])
    plt.grid(alpha=0.3)
    
    # 6. Histogram kanału niebieskiego
    plt.subplot(2, 3, 6)
    plt.fill_between(range(256), hist_blue.flatten(), color='blue', alpha=0.6)
    plt.title('Kanał niebieski (B)', fontsize=12, fontweight='bold')
    plt.xlabel('Wartość piksela (0-255)')
    plt.ylabel('Liczba pikseli')
    plt.xlim([0, 256])
    plt.grid(alpha=0.3)
    
    plt.tight_layout()
    
    # Dodaj ogólny tytuł z oceną
    fig.suptitle(f'Analiza jakości obrazu - Ocena ogólna: {results["overall_quality"]} ({results["overall_score"]:.1f}/100)', 
                 fontsize=16, fontweight='bold', y=0.998)
    
    plt.subplots_adjust(top=0.96)
    plt.show()


def print_analysis_results(results: Dict):
    """
    Wyświetla szczegółowe wyniki analizy jakości obrazu.
    
    Args:
        results: Słownik z wynikami analizy
    """
    print("\n" + "="*70)
    print("RAPORT ANALIZY JAKOŚCI OBRAZU")
    print("="*70)
    
    print(f"\n🎯 OCENA OGÓLNA: {results['overall_quality']} ({results['overall_score']:.1f}/100)")
    
    print("\n📊 SZCZEGÓŁOWA ANALIZA:")
    print("-"*70)
    
    print(f"\n1. KONTRAST:")
    print(f"   Ocena: {results['contrast_quality']} ({results['contrast_score']:.1f}/100)")
    print(f"   Odchylenie standardowe: {results['std_deviation']:.2f}")
    print(f"   Interpretacja: {'Szeroki zakres tonalny' if results['contrast_score'] >= 60 else 'Płaski, mało kontrastowy'}")
    
    print(f"\n2. EKSPOZYCJA:")
    print(f"   Ocena: {results['exposure_quality']} ({results['exposure_score']:.1f}/100)")
    print(f"   Rozkład tonów:")
    print(f"     - Cienie (0-85):    {results['shadows_percent']:.1f}%")
    print(f"     - Półtony (85-170): {results['midtones_percent']:.1f}%")
    print(f"     - Światła (170-255): {results['highlights_percent']:.1f}%")
    
    print(f"\n3. ZAKRES TONALNY:")
    print(f"   Ocena: {results['tonal_range_quality']} ({results['tonal_range_score']:.1f}/100)")
    print(f"   Wykorzystany zakres: {results['tonal_range']}/255")
    print(f"   Interpretacja: {'Pełne wykorzystanie' if results['tonal_range_score'] >= 80 else 'Ograniczony zakres'}")
    
    print(f"\n4. BALANS KOLORÓW:")
    print(f"   Ocena: {results['color_balance_quality']} ({results['color_balance_score']:.1f}/100)")
    print(f"   Średnie wartości kanałów:")
    print(f"     - Czerwony: {results['mean_red']:.1f}")
    print(f"     - Zielony:  {results['mean_green']:.1f}")
    print(f"     - Niebieski: {results['mean_blue']:.1f}")
    
    print(f"\n5. OBCIĘCIE TONÓW (CLIPPING):")
    print(f"   {results['clipping_warning']}")
    if results['clipping_blacks']:
        print(f"   ⚠ Utrata szczegółów w cieniach")
    if results['clipping_whites']:
        print(f"   ⚠ Utrata szczegółów w światłach")
    
    print("\n" + "="*70)


def main():
    """
    Główna funkcja programu.
    """
    # Przykładowe URL z Wikimedia Commons (sprawdzone i działające)
    image_urls = [
        # Wysokiej jakości zdjęcie natury
        "https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Red_Apple.jpg/1200px-Red_Apple.jpg",
        # Krajobraz górski
        "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6d/Good_Food_Display_-_NCI_Visuals_Online.jpg/1200px-Good_Food_Display_-_NCI_Visuals_Online.jpg",
        # Portret - Mona Lisa
        "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ec/Mona_Lisa%2C_by_Leonardo_da_Vinci%2C_from_C2RMF_retouched.jpg/800px-Mona_Lisa%2C_by_Leonardo_da_Vinci%2C_from_C2RMF_retouched.jpg",
    ]
    
    # Możesz zmienić URL lub dodać własny
    url = image_urls[0]
    
    print(f"Pobieranie obrazu z: {url}")
    
    try:
        # Pobierz obraz
        image = download_image(url)
        print(f"✓ Obraz pobrany pomyślnie! Rozmiar: {image.shape[1]}x{image.shape[0]} pikseli")
        
        # Oblicz histogramy
        print("Obliczanie histogramów...")
        hist_overall, hist_red, hist_green, hist_blue = calculate_histograms(image)
        print("✓ Histogramy obliczone")
        
        # Analizuj jakość
        print("Analizowanie jakości obrazu...")
        results = analyze_image_quality(hist_overall, hist_red, hist_green, hist_blue)
        print("✓ Analiza zakończona")
        
        # Wyświetl wyniki tekstowe
        print_analysis_results(results)
        
        # Wyświetl histogramy i obraz
        print("\nGenerowanie wizualizacji...")
        display_histograms(image, hist_overall, hist_red, hist_green, hist_blue, results)
        
    except Exception as e:
        print(f"❌ Błąd: {str(e)}")


if __name__ == "__main__":
    main()
