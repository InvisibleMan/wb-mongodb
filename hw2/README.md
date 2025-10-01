# ДЗ 2

## Запуск mongodb и подлючение
Используется [docker-compose.yml](./docker-compose.yml) файл из репозитория

```
$ docker-compose up -d
$ docker exec -it mongodb-hw2 mongosh -u "root" -p "password"
```

## Создать 2 коллекции (10-20 строк) с товарами и складами их наличием

**Придумываем продукты**
```
$ let goods = [
  { name: "apple", price: 100 },
  { name: "banana", price: 200 },
  { name: "orange", price: 300 },
  { name: "grape", price: 400 },
  { name: "mango", price: 500 },
  { name: "peach", price: 600 },
  { name: "pear", price: 700 },
  { name: "plum", price: 800 },
  { name: "kiwi", price: 900 },
  { name: "melon", price: 1000 },
  { name: "cherry", price: 1100 },
  { name: "watermelon", price: 1600 },
  { name: "coconut", price: 1700 },
  { name: "papaya", price: 1800 },
  { name: "pomegranate", price: 1900 },
  { name: "fig", price: 2000 }
];
```

**Придумываем склады**
```
$ let warehouses = [
  { location: "New York", capacity: 1000 },
  { location: "Los Angeles", capacity: 2000 },
  { location: "Chicago", capacity: 1500 },
  { location: "Houston", capacity: 1800 },
  { location: "Phoenix", capacity: 1200 },
  { location: "Philadelphia", capacity: 1600 },
  { location: "San Antonio", capacity: 1400 },
  { location: "San Diego", capacity: 1300 },
  { location: "Dallas", capacity: 1700 },
  { location: "San Jose", capacity: 1100 }
];
```

**Заполняем коллекции**
```
$ function addGood(good, warehouses) {
  let goodResult = db.goods.insertOne(good);
  let goodId = goodResult.insertedId;

  for (const wh of warehouses) {
    db.warehouse_goods.insertOne({
      warehouse: wh.location,
      good_id: goodId,
      quantity: Math.floor(Math.random() * 100)
    });
  }
}

$ for (const good of goods) {
  addGood(good, warehouses);
}
```

## Посчитать общее количество каждого товара на всех складах

### Вариант 1 - mapReduce
*Note*: т.к. я сохранил _id товара в warehouse_goods а не его имя, то мне придется использовать $lookup для объединения с коллекцией goods (т.к. мы не можем в mapReduce снова ходить в базу).

**Запускаем mapReduce**
```
db.warehouse_goods.mapReduce(
  function() { emit(this.good_id, this.quantity); },
  function(key, values) { return Array.sum(values); },
  { out: "temp_totals" }
);
```

**Объединяем с товарами**
```
db.temp_totals.aggregate([
  {
    $lookup: {
      from: "goods",
      localField: "_id",
      foreignField: "_id",
      as: "good_info"
    }
  },
  {
    $project: {
      name: { $arrayElemAt: ["$good_info.name", 0] },
      price: { $arrayElemAt: ["$good_info.price", 0] },
      totalQuantity: "$value",
      _id: 0
    }
  }
]);
```

### Вариант 2 - агрегация с группировкой
```
db.goods.aggregate( [
   {
      $lookup:
         {
           from : "warehouse_goods",
           localField : "_id",
           foreignField : "good_id",
           as : "warehouse_data"
         }
    },
    {
      $addFields: {
        total: { $sum: "$warehouse_data.quantity" }
      }
    },
    {
      $project: {
        _id: 0,
        name: 1,
        price: -1,
        total: 1
      },
    },
] )
```

## Остановка
`$ docker-compose down`
