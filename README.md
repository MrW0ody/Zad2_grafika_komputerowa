# Analizator Jakości Zdjęć - Analiza Histogramowa

Program do automatycznej oceny jakości zdjęć na podstawie analizy histogramu. Pobiera zdjęcia z Internetu (np. Wikimedia Commons) i przeprowadza kompleksową analizę ich właściwości.

## 📋 Opis Projektu

Program analizuje jakość obrazów poprzez:
- **Pobieranie zdalnych zdjęć** z dowolnego URL (w szczególności z Wikimedia Commons)
- **Generowanie histogramów** dla całego obrazu oraz osobno dla każdego kanału RGB
- **Automatyczną ocenę jakości** na podstawie właściwości histogramu
- **Wizualizację wyników** w formie wykresów i szczegółowych raportów

## 🎯 Kryteria Oceny Jakości

Program ocenia zdjęcia według pięciu głównych kryteriów:

### 1. **Kontrast** (30% wagi)
- Analizuje rozproszenie wartości w histogramie
- Mierzy odchylenie standardowe rozkładu tonów
- Ocenia szerokość zakresu tonalnego

**Interpretacja:**
- Wysoki kontrast = szeroki rozrzut wartości
- Niski kontrast = płaski histogram (mało zróżnicowany obraz)

### 2. **Ekspozycja** (30% wagi)
- Sprawdza rozkład tonów: cienie, półtony, światła
- Wykrywa niedoświetlenie (dominacja cieni)
- Wykrywa prześwietlenie (dominacja świateł)

**Optymalne wartości:**
- Cienie (0-85): ~20-30%
- Półtony (85-170): ~40-50%
- Światła (170-255): ~20-30%

### 3. **Zakres Tonalny** (20% wagi)
- Sprawdza wykorzystanie pełnej skali 0-255
- Ocenia czy histogram jest "ściśnięty"
- Większy zakres = większy potencjał szczegółów

### 4. **Balans Kolorów** (20% wagi)
- Porównuje średnie wartości kanałów RGB
- Wykrywa dominację kolorową
- Ocenia naturalność barw

### 5. **Clipping (Obcięcie Tonów)**
- Wykrywa utratę szczegółów w cieniach/światłach
- Sprawdza czy za dużo pikseli ma wartość 0 lub 255
- Ostrzega przed utratą informacji

## 🚀 Instalacja i Uruchomienie

### Wymagania
- Python 3.7+
- pip

### Instalacja zależności

```bash
pip install -r requirements.txt
```

lub ręcznie:

```bash
pip install numpy opencv-python matplotlib requests
```

### Uruchomienie programu

```bash
python image_quality_analyzer.py
```

## 📊 Przykładowe Użycie

Program domyślnie analizuje zdjęcie z Wikimedia Commons. Możesz zmienić URL w funkcji `main()`:

```python
image_urls = [
    "https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Red_Apple.jpg/1200px-Red_Apple.jpg",
    # Dodaj własne URL tutaj
]
url = image_urls[0]
```

## 📈 Wyniki Analizy

Program generuje:

### 1. Raport Tekstowy
```
======================================================================
RAPORT ANALIZY JAKOŚCI OBRAZU
======================================================================

🎯 OCENA OGÓLNA: Dobra (77.0/100)

📊 SZCZEGÓŁOWA ANALIZA:
----------------------------------------------------------------------

1. KONTRAST:
   Ocena: Doskonały (94.7/100)
   Odchylenie standardowe: 69.13

2. EKSPOZYCJA:
   Ocena: Prześwietlone (56.4/100)
   Rozkład tonów:
     - Cienie (0-85):    12.9%
     - Półtony (85-170): 35.3%
     - Światła (170-255): 51.8%

...
```

### 2. Wizualizacje
Program wyświetla 6 wykresów:
1. Oryginalny obraz
2. Histogram ogólny (skala szarości)
3. Histogramy RGB nałożone
4. Histogram kanału czerwonego
5. Histogram kanału zielonego
6. Histogram kanału niebieskiego

## 🔬 Algorytm Oceny

### Wzór na ocenę ogólną:
```
Ocena = Kontrast × 0.3 + Ekspozycja × 0.3 + Zakres_Tonalny × 0.2 + Balans_Kolorów × 0.2
```

### Skala ocen:
- **85-100**: Doskonała jakość
- **70-84**: Dobra jakość
- **50-69**: Średnia jakość
- **0-49**: Słaba jakość

## 📚 Źródła Wiedzy o Histogramach

Program bazuje na zasadach analizy histogramów z:
- [Photography Life - Understanding Histograms](https://photographylife.com/understanding-histograms-in-photography)
- [Adobe - How to Read a Histogram](https://www.adobe.com/uk/creativecloud/photography/discover/how-to-read-a-histogram.html)

## 🛠️ Funkcje Programu

### `download_image(url)`
Pobiera obraz z podanego URL z obsługą User-Agent.

### `calculate_histograms(image)`
Oblicza histogramy dla całego obrazu i każdego kanału RGB.

### `analyze_image_quality(hist_overall, hist_red, hist_green, hist_blue)`
Główny algorytm analizy - zwraca szczegółowy raport jakości.

### `display_histograms(image, histograms, results)`
Generuje wizualizację obrazu i histogramów z oceną.

### `print_analysis_results(results)`
Wyświetla szczegółowy raport tekstowy.

## 📝 Przykłady Analizy

### Dobrze zrównoważone zdjęcie:
- Kontrast: 80-100
- Ekspozycja: równomierny rozkład
- Zakres tonalny: >90%
- Balans kolorów: >80

### Prześwietlone zdjęcie:
- Światła > 30%
- Histogram przesunięty w prawo
- Możliwe clipping bieli

### Niedoświetlone zdjęcie:
- Cienie > 40%
- Histogram przesunięty w lewo
- Możliwe clipping czerni

## ⚙️ Konfiguracja

Możesz dostosować parametry oceny w funkcji `analyze_image_quality()`:
- Progi dla ekspozycji
- Wagi poszczególnych kryteriów
- Definicje zakresów tonalnych

## 🔍 Rozszerzenia

Program można rozszerzyć o:
- Analizę lokalną (histogram dla fragmentów obrazu)
- Wykrywanie szumu
- Ocenę ostrości
- Analizę nasycenia kolorów
- Porównywanie wielu obrazów

## 📄 Licencja

Projekt edukacyjny - wolny do użytku.

## 👤 Autor

Projekt stworzony jako zadanie z grafiki komputerowej - analiza jakości zdjęć na podstawie histogramów.
