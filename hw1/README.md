# ДЗ 1

## Запуск mongodb и подлючение
Используется [docker-compose.yml](./docker-compose.yml) файл из репозитория

```
$ docker-compose up -d

$ docker exec -it mongodb-hw1 mongosh -u "root" -p "password"
```

## Создать коллекцию со случайным количеством элементов
```
$ function insertMany(max) {
  for (var i=0; i < max; i++){
    db.items.insertOne({num: i})
  }
}

$ insertMany(Math.random()*100)
```

## Посчитать количестов элементов
`$ db.items.countDocuments({})`

## Остановка
`$ docker-compose down`
