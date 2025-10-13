# ДЗ 3

## Запуск mongodb и подлючение
Используется [docker-compose.yml](./docker-compose.yml) файл из репозитория

```
$ docker-compose up -d
$ docker exec -it mongodb-hw3 mongosh -u "root" -p "password"
```

## Создать коллекцию (~20 строк) с товарами и их характеристиками

**Придумываем товары**
```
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

// Insert 25 random goods
$ for (let i = 0; i < 25; i++) {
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

**Создаем wildcard index**
```
$ db.goods.createIndex( { "$**": "text" } )
```

**Проверяем текущие индексы**
```
$ db.goods.getIndexes()
```

**Тестируем полнотекстовый поиск**
```
$ db.goods.explain().find( { $text: { $search: 'Plastic' }} )
$ db.goods.explain().find( { $text: { $search: 'Orange' }} )
```

**Видим что используется текстовый индекс**
```
...
winningPlan: {
      isCached: false,
      stage: 'TEXT_MATCH',
      indexPrefix: {},
      indexName: '$**_text',
      parsedTextQuery: {
        terms: [ 'plastic' ],
        negatedTerms: [],
        phrases: [],
        negatedPhrases: []
      },
      textIndexVersion: 3,
      inputStage: {
        stage: 'FETCH',
        inputStage: {
          stage: 'IXSCAN',
          keyPattern: { _fts: 'text', _ftsx: 1 },
          indexName: '$**_text',
          isMultiKey: true,
          isUnique: false,
          isSparse: false,
          isPartial: false,
          indexVersion: 2,
          direction: 'backward',
          indexBounds: {}
        }
      }
    },
    ...
```

**Удаляем полнотекстовый индекс**
```
$ db.goods.dropIndex("$**_text")
```

## Остановка контейнера
```
$ docker-compose down
```
