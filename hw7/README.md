# ДЗ 7

## Запуск mongodb и подлючение
Используется [docker-compose.yml](./docker-compose.yml) файл из репозитория

__Note:__ [Реализация по мотивам](https://percona.community/blog/2025/03/18/setting-up-and-monitoring-mongodb-8-replica-sets-with-pmm-3-using-docker-a-beginner-friendly-guide/)

**Включаем шифрование между репликами**
Для того что бы работало шифрование между репликами создаем файли и назначаем ему права (только текущему пользователю)
```
$ openssl rand -base64 128 > secrets/mongodb-keyfile
$ chmod 600 secrets/mongodb-keyfile
```

**Поднимаем реплика сет, мониторинг, агент и приложение-клиент**
```
$ docker-compose up -d
```

**Авторизуемся в Grafana**

- [Локальная Grafana](https://localhost/)

Дожидаемся окончания автонастройки и переходим в раздел MondogDB ReplicaSet:
- [MondogDB ReplicaSet Summary](https://localhost/graph/d/mongodb-replicaset-summary/mongodb-replset-summary)

**Останавливаем первую реплику**
```
$ docker stop mongodb-hw7-rs101
```

После этого primary должен переключиться на вторую реплику (проверяем в монгоШелле):
```
$ docker exec -it mongodb-hw7-rs102 mongosh -u "root" -p "password" --port 28017
$ rs.isMaster().primary
"mongodb-hw7-rs102:28017"
```

**Заново поднимаем первую реплику**
```
$ docker start mongodb-hw7-rs101
```
[Видим в Grafana что первая реплика подтянулась обратно в кластер](images/rs_balancing.png)

## Тестирование на нагрузке
После того как primary переключился на 2 инстранс, подключаемся к нем у генерим данные [см. hw3](../hw3/README.md):
```
$ docker exec -it mongodb-hw7-rs102 mongosh -u "root" -p "password" --port 28017

// 30 random product names
$ let names = [
  "Laptop", "Smartphone", "Tablet", "Headphones", "Smartwatch",
  "Camera", "Printer", "Monitor", "Keyboard", "Mouse",
  "Speaker", "Router", "External Hard Drive", "USB Flash Drive", "Webcam",
  "Microphone", "Projector", "Gaming Console", "VR Headset", "Smart Home Hub",
  "Fitness Tracker", "E-Reader", "Drone", "Action Camera", "Smart Light Bulb",
  "Smart Thermostat", "Electric Scooter", "3D Printer", "Smart Door Lock", "Wireless Charger", "Portable Power Bank"
]

// 10 random qualities of goods
$ let qualities = [
  "New", "Used", "Refurbished", "Open Box", "Damaged",
  "Incomplete", "For Parts", "Working", "Non-Working", "Like New"
]

// 10 random types of materials
$ let materials = [
  "Plastic", "Metal", "Glass", "Wood", "Ceramic",
  "Leather", "Rubber", "Fabric", "Carbon Fiber", "Aluminum"
]

// 10 random colors
$ let colors = [
  "Red", "Blue", "Green", "Black", "White",
  "Yellow", "Purple", "Orange", "Gray", "Pink"
]

// Insert 25000 random goods
$ for (let i = 0; i < 25000; i++) {
  db.goods.insertOne({
    name: qualities[Math.floor(Math.random() * qualities.length)] + ' ' + names[Math.floor(Math.random() * names.length)],
    material: Array.from(
      { length: Math.floor(Math.random() * 3) + 1 },
      () => materials[Math.floor(Math.random() * materials.length)]
    ),
    color: Array.from(
      { length: Math.floor(Math.random() * 2) + 1 },
      () => colors[Math.floor(Math.random() * colors.length)]
    ),
    price: Math.floor(Math.random() * 1000) + 100
  });
}
```

У нас уже запущен контейнер с Flask приложением, которое отдает данные из mongodb по HTTP протоколу (http://127.0.0.1:5500/) З случайных документа.
```
$ http://127.0.0.1:5500/
```

После того как данные сгенерированы, запускаем нагрузочное тестирование с помощью ApacheBench (__note:__ на MacOS она уже установлена):
```
ab -n 100000 -c 1000 -g out.data http://127.0.0.1:5500/
```

К сожалению не получилось вызвать серьезную нагрузку на кластер, так как контейнер с Flask приложением не справляется с таким количеством одновременных подключений.

[Результаты мониторинга кластера в данный момент](images/ab_test.png)

## Остановка
```
$ docker-compose down
```
