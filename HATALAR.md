# BeePlan Projesi - Tespit Edilen Hatalar

Bu dosya video sunumu için tespit edilen hataları listeler. Hatalar test case sırasına göre düzenlenmiştir.

---

## TC-BP-01: JSON Dosyası Bulunamadı

### HATA 1: FileNotFoundError Exception Handling
- **Test ID**: TC-BP-01
- **Modül**: `main.py` - `_load_from_json()` metodu
- **Satır**: 94-96
- **Problem**: `FileNotFoundError` exception yakalanmıyor. Var olmayan bir dosya yolu seçildiğinde program crash olur.
- **Etki**: Program crash olabilir, kullanıcıya anlamlı hata mesajı gösterilmez
- **Çözüm**: `try-except FileNotFoundError` bloğu eklenmeli, kullanıcıya uyarı mesajı gösterilmeli
- **Öncelik**: **Critical**

**Kod:**
```python
def _load_from_json(self, path: Path) -> None:
    # HATA 1: Exception handling eksik - dosya okuma hatası yakalanmıyor
    with open(path, "r", encoding="utf-8") as f:  # FileNotFoundError riski
        data = json.load(f)
```

---

## TC-BP-02: Bozuk JSON Yükleme

### HATA 1b: JSONDecodeError Exception Handling
- **Test ID**: TC-BP-02
- **Modül**: `main.py` - `_load_from_json()` metodu
- **Satır**: 97
- **Problem**: `json.JSONDecodeError` exception yakalanmıyor. Bozuk/geçersiz JSON formatı yüklendiğinde program crash olur.
- **Etki**: Program crash olabilir, kullanıcıya anlamlı hata mesajı gösterilmez
- **Çözüm**: `try-except JSONDecodeError` bloğu eklenmeli, kullanıcıya "Geçersiz JSON formatı" uyarısı gösterilmeli
- **Öncelik**: **Critical**

**Kod:**
```python
    data = json.load(f)  # JSONDecodeError riski
```

---

## TC-BP-03: Eksik Key İçeren JSON

### HATA 2: JSON Data Validation
- **Test ID**: TC-BP-03
- **Modül**: `main.py` - `_load_from_json()` metodu
- **Satır**: 98-101
- **Problem**: `data` None olabilir veya gerekli key'ler (`instructors`, `rooms`, `courses`) eksik olabilir. Validation yapılmadan direkt kullanılıyor.
- **Etki**: Program crash olabilir (`KeyError`) veya yanlış/eksik veri ile ilerleme riski
- **Çözüm**: Data validation eklenmeli:
  - `data` None kontrolü
  - Gerekli key'lerin varlığı kontrolü
  - Boş listeler için uyarı
- **Öncelik**: **High**

**Kod:**
```python
    # HATA 2: Validation eksik - data None olabilir veya key'ler eksik olabilir
    self.instructors = [Instructor(**ins) for ins in data.get("instructors", [])]
    self.rooms = [Room(**room) for room in data.get("rooms", [])]
    self.courses = [Course(**course) for course in data.get("courses", [])]
```

---

## TC-BP-04: Generate Sırasında Exception

### HATA 12: Generate Metodu Exception Handling
- **Test ID**: TC-BP-04
- **Modül**: `main.py` - `_on_generate()` metodu
- **Satır**: 107
- **Problem**: `scheduler.generate()` exception fırlatabilir ama yakalanmıyor. Geçersiz veri veya internal hata durumunda GUI crash olur.
- **Etki**: GUI crash olabilir, kullanıcı deneyimi bozulur
- **Çözüm**: `try-except` bloğu eklenmeli, exception yakalanıp kullanıcıya anlamlı hata mesajı gösterilmeli
- **Öncelik**: **Critical**

**Kod:**
```python
    # HATA 12: Exception handling eksik - generate() exception fırlatabilir
    result = self.scheduler.generate()  # Exception riski
```

---

## TC-BP-05: Day/Hour Listede Yok

### HATA 3: Index Out of Range - Render Schedule
- **Test ID**: TC-BP-05
- **Modül**: `main.py` - `_render_schedule()` metodu
- **Satır**: 146-147
- **Problem**: `slot.hour` veya `slot.day` değerleri `self.hours` veya `self.days` listesinde yoksa `ValueError: ... is not in list` fırlatır.
- **Etki**: Program crash olabilir, schedule render edilemez
- **Çözüm**: 
  - `try-except ValueError` bloğu eklenmeli VEYA
  - `if slot.hour in self.hours and slot.day in self.days:` kontrolü eklenmeli
  - Geçersiz slot'lar skip edilmeli veya uyarı verilmeli
- **Öncelik**: **High**

**Kod:**
```python
        # HATA 3: Index out of range riski - slot.hour veya slot.day geçersiz olabilir
        row = self.hours.index(slot.hour)  # ValueError if slot.hour not in self.hours
        col = self.days.index(slot.day)    # ValueError if slot.day not in self.days
```

---

## TC-BP-06: Slot/Course/Room None

### HATA 4: None Check - Render Schedule
- **Test ID**: TC-BP-06
- **Modül**: `main.py` - `_render_schedule()` metodu
- **Satır**: 145-148
- **Problem**: `slot`, `slot.course`, `slot.room` None olabilir. `AttributeError` riski var.
- **Etki**: Program crash olabilir (`AttributeError: 'NoneType' object has no attribute 'code'`)
- **Çözüm**: None kontrolü eklenmeli:
  ```python
  if slot is None or slot.course is None or slot.room is None:
      continue  # Skip invalid slots
  ```
- **Öncelik**: **High**

**Kod:**
```python
        # HATA 4: None check eksik - slot, slot.course, slot.room None olabilir
        item = QTableWidgetItem(f"{slot.course.code}\n{slot.room.id}")  # AttributeError if None
```

---

## TC-BP-07: Course/Room None

### HATA 5: None Check - Check Constraints
- **Test ID**: TC-BP-07
- **Modül**: `scheduler.py` - `_check_constraints()` metodu
- **Satır**: 117-120
- **Problem**: `slot.course`, `slot.room` None olabilir. `AttributeError` riski var.
- **Etki**: `AttributeError` riski, constraint check başarısız olur
- **Çözüm**: None kontrolü eklenmeli, None olan slot'lar invalid olarak işaretlenmeli
- **Öncelik**: **High**

**Kod:**
```python
    def _check_constraints(self, slot: ScheduleSlot, existing: List[ScheduleSlot]) -> Tuple[bool, str]:
        # HATA 5: None check eksik - slot, slot.course, slot.room None olabilir
        course = slot.course  # AttributeError if None
        day = slot.day
        hour = slot.hour
        room = slot.room  # AttributeError if None
```

---

## TC-BP-08: Current Listesinde None Slot

### HATA 10: None Check - Build Candidates
- **Test ID**: TC-BP-08
- **Modül**: `scheduler.py` - `_build_candidates()` metodu
- **Satır**: 78-81
- **Problem**: `current` listesindeki `slot` None olabilir. Load balancing hesaplaması sırasında `AttributeError` riski.
- **Etki**: `AttributeError` riski, candidate generation başarısız olur
- **Çözüm**: None kontrolü eklenmeli:
  ```python
  for slot in current:
      if slot is None:
          continue
      day_load[slot.day] += 1
  ```
- **Öncelik**: **Medium**

**Kod:**
```python
        for slot in current:
            # HATA 10: None check eksik - slot None olabilir
            day_load[slot.day] += 1  # AttributeError if None
            hour_load[slot.hour] += 1
```

---

## TC-BP-09: Result veya Result.Slots None

### HATA 13: None Check - Generate Result
- **Test ID**: TC-BP-09
- **Modül**: `main.py` - `_on_generate()` metodu
- **Satır**: 108-110
- **Problem**: `result` veya `result.slots` None olabilir. Render sırasında `AttributeError` riski.
- **Etki**: `AttributeError` riski, GUI crash olabilir
- **Çözüm**: None kontrolü eklenmeli:
  ```python
  if result is None or result.slots is None:
      QMessageBox.warning(self, "Error", "Sonuç üretilemedi")
      return
  ```
- **Öncelik**: **High**

**Kod:**
```python
        # HATA 13: None check eksik - result veya result.slots None olabilir
        if result.success:
            self._render_schedule(result.slots)  # AttributeError if None
```

---

## TC-BP-10: Negatif Kapasite / Öğrenci Sayısı

### HATA 6: Capacity Validation
- **Test ID**: TC-BP-10
- **Modül**: `scheduler.py` - `_check_constraints()` metodu
- **Satır**: 127-130
- **Problem**: `room.capacity` ve `course.students_count` negatif olabilir. Validation yapılmıyor.
- **Etki**: Mantıksal hata, yanlış sonuçlar. Negatif değerlerle karşılaştırma yapılır.
- **Çözüm**: Negatif değer kontrolü eklenmeli:
  ```python
  if room.capacity < 0 or course.students_count < 0:
      return False, "Invalid capacity or student count"
  ```
- **Öncelik**: **Medium**

**Kod:**
```python
        # HATA 6: Validation eksik - capacity ve students_count negatif olabilir
        if room.capacity < course.students_count:
            return False, "Room capacity exceeded"
        if course.is_lab and course.students_count > 40:
            return False, "Lab capacity > 40"
```

---

## TC-BP-11: Duration 0/Negatif

### HATA 11: Duration Validation
- **Test ID**: TC-BP-11
- **Modül**: `scheduler.py` - `_build_candidates()` metodu
- **Satır**: 85-87
- **Problem**: `course.duration` 0 veya negatif olabilir. Validation yapılmıyor.
- **Etki**: 
  - `duration = 0`: Sonsuz döngü riski (`range(hour, hour + 0)` boş)
  - `duration < 0`: Yanlış hesaplamalar, mantıksal hata
- **Çözüm**: Duration validation eklenmeli:
  ```python
  if course.duration <= 0:
      continue  # Skip invalid courses
  ```
- **Öncelik**: **Medium**

**Kod:**
```python
                # HATA 11: Boundary check eksik - course.duration 0 veya negatif olabilir
                if hour + course.duration > 18:
                    continue
```

---

## TC-BP-12: Lab Oda Filtresi Hatası

### HATA 9: Room Filter Logic
- **Test ID**: TC-BP-12
- **Modül**: `scheduler.py` - `_build_candidates()` metodu
- **Satır**: 72
- **Problem**: `r.is_lab == course.is_lab or not course.is_lab` ifadesi **her zaman True** döner.
  - Eğer `course.is_lab = False` ise: `False or True = True` (tüm odalar seçilir)
  - Eğer `course.is_lab = True` ise: `True or False = True` (tüm odalar seçilir)
- **Etki**: Lab dersleri için normal odalar da seçilebilir, yanlış sonuçlar. Constraint ihlali.
- **Çözüm**: Mantık düzeltilmeli:
  ```python
  candidate_rooms = [r for r in self.rooms if r.is_lab == course.is_lab]
  ```
- **Öncelik**: **Critical** (Logic hatası)

**Kod:**
```python
        # HATA 9: Logic hatası - Room filtresi yanlış: "or not course.is_lab" her zaman True döner
        # Bu yüzden lab dersleri için de normal odalar seçilebilir
        candidate_rooms = [r for r in self.rooms if r.is_lab == course.is_lab or not course.is_lab]
```

---

## TC-BP-13: "Year Overlap" Unreachable / Kontrol Sırası

### HATA 8: Unreachable Code - Year Overlap
- **Test ID**: TC-BP-13
- **Modül**: `scheduler.py` - `_check_constraints()` metodu
- **Satır**: 148-156
- **Problem**: "Year overlap" kontrolü **asla çalışmaz** çünkü yukarıdaki "Timeslot already occupied" kontrolü önce çalışıyor ve aynı koşulu kontrol ediyor.
- **Etki**: Logic hatası, yanlış sonuçlar. Year overlap kontrolü hiçbir zaman yapılmaz.
- **Çözüm**: Kontrol sırası düzeltilmeli veya birleştirilmeli:
  ```python
  # Önce year overlap kontrolü, sonra genel timeslot kontrolü
  for s in existing:
      if s.day == day and s.hour == hour:
          if s.course.year == course.year:
              return False, "Year overlap"
          return False, "Timeslot already occupied"
  ```
- **Öncelik**: **High** (Logic hatası)

**Kod:**
```python
        # HATA 7: Logic hatası - Bu kontrol yukarıdaki "Timeslot already occupied" ile duplicate
        # Aynı şeyi iki kere kontrol ediyoruz, gereksiz performans kaybı
        # Avoid any two courses sharing the same day/hour, regardless of room or year
        for s in existing:
            if s.day == day and s.hour == hour:
                return False, "Timeslot already occupied"

        # HATA 8: Logic hatası - Bu kontrol yukarıdaki ile çakışıyor
        # Eğer yukarıdaki kontrol geçerse, bu kontrol asla çalışmaz çünkü aynı koşulu kontrol ediyor
        # Year-level: avoid clashes for same year
        for s in existing:
            if s.day == day and s.hour == hour and s.course.year == course.year:
                return False, "Year overlap"
```

### HATA 7: Duplicate Constraint Check
- **Test ID**: TC-BP-13 (ilişkili)
- **Modül**: `scheduler.py` - `_check_constraints()` metodu
- **Satır**: 148-156
- **Problem**: "Timeslot already occupied" ve "Year overlap" kontrolleri aynı koşulu iki kere kontrol ediyor. Gereksiz performans kaybı.
- **Etki**: Gereksiz performans kaybı, kod tekrarı
- **Çözüm**: Kontroller birleştirilmeli (yukarıdaki çözümle birlikte)
- **Öncelik**: **Medium** (Code quality)

---

## Özet Tablosu

| Test ID  | Hata No | Öncelik  | Kategori              | Modül                    |
|----------|---------|----------|-----------------------|--------------------------|
| TC-BP-01 | HATA 1  | Critical | Exception Handling    | main.py `_load_from_json` |
| TC-BP-02 | HATA 1b | Critical | Exception Handling    | main.py `_load_from_json` |
| TC-BP-03 | HATA 2  | High     | Validation            | main.py `_load_from_json` |
| TC-BP-04 | HATA 12 | Critical | Exception Handling    | main.py `_on_generate`    |
| TC-BP-05 | HATA 3  | High     | Index Out of Range    | main.py `_render_schedule` |
| TC-BP-06 | HATA 4  | High     | None Check            | main.py `_render_schedule` |
| TC-BP-07 | HATA 5  | High     | None Check            | scheduler.py `_check_constraints` |
| TC-BP-08 | HATA 10 | Medium   | None Check            | scheduler.py `_build_candidates` |
| TC-BP-09 | HATA 13 | High     | None Check            | main.py `_on_generate`    |
| TC-BP-10 | HATA 6  | Medium   | Validation            | scheduler.py `_check_constraints` |
| TC-BP-11 | HATA 11 | Medium   | Validation            | scheduler.py `_build_candidates` |
| TC-BP-12 | HATA 9  | Critical | Logic Hatası          | scheduler.py `_build_candidates` |
| TC-BP-13 | HATA 8  | High     | Logic Hatası          | scheduler.py `_check_constraints` |
| TC-BP-13 | HATA 7  | Medium   | Code Quality          | scheduler.py `_check_constraints` |

---

## Video Sunumu İçin Öneriler

1. **TC-BP-12 (HATA 9)** ile başla - En kolay anlaşılır logic hatası, görsel olarak gösterilebilir
2. **TC-BP-01, TC-BP-02, TC-BP-04** - Exception handling önemini göster (Critical hatalar)
3. **TC-BP-05, TC-BP-06** - Runtime hatalarını göster (Index, None)
4. **TC-BP-13 (HATA 8, HATA 7)** - Code quality ve optimization önemini göster

## Test Senaryoları

1. **Geçersiz JSON dosyası yükle** → TC-BP-01, TC-BP-02
2. **Eksik key'li JSON yükle** → TC-BP-03
3. **Geçersiz slot değerleri ile render et** → TC-BP-05, TC-BP-06
4. **Lab dersi için normal oda seçilmesini göster** → TC-BP-12 (HATA 9)
5. **Exception handling olmadan crash göster** → TC-BP-01, TC-BP-02, TC-BP-04
6. **Year overlap kontrolünün çalışmadığını göster** → TC-BP-13 (HATA 8)
