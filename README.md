# Lane Detect Frame (ROS 2)

Bu repository, **ROS 2** kullanarak **OpenCV** ve **cv_bridge** kütüphanelerini kullanarak **siyah şerit takibi yapan bir robot yazılımı** içerir. Paket, robotun kamerası üzerinden siyah yol şeritlerini tespit ederek, şeridi takip etmesini sağlar.

## Paket Hakkında
- **serit_takibi**: Kameradan alınan görüntüleri işleyerek siyah şeritleri tespit eder ve robotun şeridi takip etmesini sağlar. Eğer şerit kaybolursa, robot şeridi yeniden bulmak için arama yapar.

## Kodun Detaylı Açıklaması

Bu yazılım, robotun **siyah şerit takip** görevini yerine getirmesi için tasarlanmıştır. Robot, kameradan aldığı görüntülerle şeridi tespit eder ve bu şeridi takip etmek için hareket eder. Şerit kaybolduğunda, robot önceki hareket yönüne göre dönerek şeridi tekrar bulmaya çalışır.

### 1. **`SmartBlackLaneFollower` Node'u**
- **`SmartBlackLaneFollower`** sınıfı, robotun şerit takip etmesini sağlayan **ROS 2 node**'udur.
- Bu node, kameradan alınan görüntüleri işlemek için **`cv_bridge`** ve **OpenCV** kütüphanelerini kullanır.
- Ayrıca, robotun hareketlerini kontrol etmek için **`geometry_msgs/Twist`** mesajları yayınlar.

### 2. **Görüntü İşleme ve Şerit Tespiti**
- Kameradan alınan görüntüler, **`image_callback`** fonksiyonu ile işlenir.
- **Siyah şerit tespiti** için, görüntüdeki siyah renk aralığına sahip pikselleri ayıklamak amacıyla **renk maskeleme** yapılır:
    - **`lower_black`** ve **`upper_black`** ile siyah renkli piksellerin aralığı belirlenir.
    - Bu maskeyle sadece siyah şeritler çıkarılır ve robot şeridi tespit eder.

### 3. **Şerit Takibi**
- Şerit bulunduğunda:
    - **Moments** fonksiyonu kullanılarak, maskelenmiş alandaki şeridin **merkezi** tespit edilir.
    - Şeridin merkezi ile görüntü genişliği karşılaştırılır. Bu fark, robotun **dönme** miktarını belirler:
        - Eğer şerit sağda ise, robot **sağa** döner.
        - Eğer şerit solda ise, robot **sola** döner.
    - Robot, şeridi takip etmek için **ileriye hareket eder** (`linear.x = 0.4`).

### 4. **Şerit Bulunamadığında Arama**
- Eğer şerit kaybolursa:
    - Robot önceki son hareket yönüne göre **dönmeye** başlar (`angular.z = 0.3` veya `-0.3`).
    - Robot, şeridi bulmaya çalışırken en fazla 20 kez dönme hareketi yapar. Eğer şerit hala bulunamazsa, robot **durur**.

### 5. **Şerit Takibi ve Arama Döngüsü**
- **Son Yön**:
    - Robotun son dönüş yönü, şeridi kaybettiğinde **robotun hangi yöne dönmesi gerektiğini** belirler. Eğer robot sağa döndüyse, bir sonraki arama **sola** yapılır.
- **Dönüş Sayısı**:
    - Robotun şeridi bulmak için yaptığı **dönüş denemesi** sayısı `max_search_attempts` ile sınırlıdır (bu örnekte 20 kez).

### 6. **Hareket ve Görüntü Gösterimi**
- **`Twist` mesajları** ile robotun hareketi kontrol edilir:
    - `linear.x` robotun ileri hareket hızını kontrol eder.
    - `angular.z` robotun dönüş hızını kontrol eder.
- Robotun bulunduğu ortamda **şerit tespiti** yapılan noktalar, **yeşil daireyle** ekranda gösterilir. Ayrıca, **maskelenmiş görüntü** de gösterilir.

### 7. **Node’un Başlatılması**
- `main()` fonksiyonu, **ROS 2** ortamında **`SmartBlackLaneFollower`** node’unu başlatır.
- Node, **ROS 2**'nin mesajlaşma ve haberleşme sistemini kullanarak robotun hareketini kontrol eder ve görüntü verilerini işler.

---

## Gereksinimler
- **ROS 2** (Humble veya Foxy sürümleri)
- **OpenCV**: Görüntü işleme için
- **cv_bridge**: ROS mesajları ile OpenCV arasında veri dönüşümü için

## Kurulum
Aşağıdaki adımları izleyerek bu paketi kurabilirsiniz:

1. **ROS 2 Workspace**'inizi oluşturun ve src dizinine gidin:

   ```bash
   cd ~/ros2_ws/src
