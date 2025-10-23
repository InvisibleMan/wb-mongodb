# ДЗ 5

## Запуск mongodb и подлючение
Используется [docker-compose.yml](./docker-compose.yml) файл из репозитория

```
$ docker-compose up -d
$ docker exec -it mongodb-hw5 mongosh -u "root" -p "password"
```

## Настроить аутентификацию и валидацию

### Аутентификация
**Создаем пользователя в этой же базе данных (admin)**
```
$ use admin
$ db.createUser({
  user: "user1",
  pwd: "password1",
  roles: [ { role: "readWrite", db: "admin" } ]
})
```
**Переподключаемся с новым пользователем**
```
$ exit
$ docker exec -it mongodb-hw5 mongosh -u "user1" -p "password1" --authenticationDatabase "admin"
```

**Пробуем создать коллекцию или посмотреть какие коллекции есть (в db 'test')**
```
$ db.createCollection("items")
$ show collections
```

**Видим ошибку доступа**
```
MongoServerError[Unauthorized]: not authorized on test to execute command { create: "testCollection", lsid: { id: UUID("...") }, $db: "test" }
```

**Выбираем базу данных admin и создаем коллекцию**
```
$ use admin
$ db.items.insertOne({ name: "item1" })
$ show collections
items
system.users
system.version
```

**При этом доступа к коллекции system.users нет т.к. мы обычный пользователь**
```
$ db.system.users.find({})
MongoServerError[Unauthorized]: not authorized on admin to execute command { find: "system.users", filter: {}, lsid: { id: UUID("59942e66-c85c-48ab-9a8e-e2e6e01fc534") }, $db: "admin" }
```

**Пробуем создать еще одного пользователя но уже root (в bd admin)**
```
$ exit
$ docker exec -it mongodb-hw5 mongosh -u "root" -p "password" --authenticationDatabase "admin"
$ use admin
$ db.createUser({
  user: "root2",
  pwd: "password2",
  roles: [ { role: "root", db: "admin" } ]
})
$ exit
$ docker exec -it mongodb-hw5 mongosh -u "root2" -p "password2" --authenticationDatabase "admin"
$ db.system.users.find()
// Видим всех пользователей
```

### Валидация
**Создаем коллекцию с валидацией**

В системной db 'admin' не разрешено создавать коллекции, поэтому переключаемся на test
```
$ use test
// Премию не дают за математикам :)
// Премии начали давать с 1901 года
$ db.createCollection("nobelprizes" , {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["year", "category", "laureates"],
      properties: {
        year: {
          bsonType: "string",
          pattern: "^(19[0-9][0-9]|2[0-9]{3})$", // 1910-1999 или 2000-2999
          minLength: 4,
          maxLength: 4,
          description: "must be a 4-digit string year greater than 1900"
        },
        category: {
          bsonType: "string",
          not: {
            enum: ["math"]
          },
          description: "must be a string and not equal to 'math'"
        },
        laureates: {
          bsonType: "array",
          minItems: 1, // не нулевой массив (минимум 1 элемент)
          items: {
            bsonType: "object",
            required: ["firstname", "surname"],
            properties: {
              firstname: {
                bsonType: "string",
                description: "must be a string"
              },
              surname: {
                bsonType: "string",
                description: "must be a string"
              }
            }
          },
          description: "must be a non-empty array of objects with name property"
        }
      }
    }
  },
  validationLevel: "strict",
  validationAction: "error"
})
```

**Пробуем вставить валидный документ**
```
$ db.nobelprizes.insertOne({
  year: "2023",
  category: "physics",
  laureates: [
    { firstname: "John", surname: "Doe" }
  ]
})
$ db.nobelprizes.insertOne({
  year: "2022",
  category: "chemistry",
  laureates: [
    { firstname: "Marie", surname: "Curie" }
  ]
})
// Успешно
$ db.nobelprizes.countDocuments()
2
```

**Пробуем вставить невалидный документ (категория math)**
```
$ db.nobelprizes.insertOne({
  year: "2023",
  category: "math",
  laureates: [
    { firstname: "John", surname: "Doe" }
  ]
})
// Ошибка валидации
MongoServerError: Document failed validation
Additional information:
...
          propertyName: 'category',
            description: "must be a string and not equal to 'math'",
...

// можно удалить валидатор (но не будем пока)
$ db.runCommand( { collMod: "nobelprizes",
   validator: {
      $jsonSchema : {
       }
  }
})
```

## Импорт экспорт данных
**Импортируем данные из файла (предварительно скачанного из Nobel Prize API)**
```
// заходим в контейнер
$ docker exec -it mongodb-hw5 /bin/bash
$ cd /var/data/backups/

$ wget -O /var/data/backups/prizes.json https://api.nobelprize.org/v1/prize.json
// Файл содержит объект с полем prizes - массивом документов
// Удаляем руками root объект и оставляем только массив документов

// запускаем импорт
$ mongoimport --port 27017 -u root -p password --authenticationDatabase "admin" -d test -c nobelprizes --file /var/data/backups/prizes.json --jsonArray
603 document(s) imported successfully. 79 document(s) failed to import
// 79 документов не прошло валидацию (отсутвует атрибут laureates и т.д.)


$ db.nobelprizes.countDocuments()
603
```

**Делаем бакэап БД**
```
$ mongodump --port 27017 -u root -p password --authenticationDatabase "admin" --db test --out /var/data/backups/`date +"%y-%m-%d"`
2025-10-23T17:07:21.293+0000    writing test.nobelprizes to /var/data/backups/25-10-23/test/nobelprizes.bson
2025-10-23T17:07:21.295+0000    done dumping test.nobelprizes (603 documents)
```

**Удаляем коллекцию**
```
$ docker exec -it mongodb-hw5 mongosh -u "root" -p "password"

$ db.nobelprizes.drop()
true
$ db.nobelprizes.countDocuments()
0
```

## Восстанавливаем из бэкапа в новую БД
**Восстанавливаем в новую БД newdb**
```
$ docker exec -it mongodb-hw5 /bin/bash

$ mongorestore --port 27017 -u root -p password --authenticationDatabase "admin" --db newdb /var/data/backups/25-10-23/test/

2025-10-23T17:13:23.650+0000    603 document(s) restored successfully. 0 document(s) failed to restore.
```

## Проверяем что данные восстановлены
```
$ docker exec -it mongodb-hw5 mongosh -u "root" -p "password" --authenticationDatabase "admin"
$ use newdb
$ db.nobelprizes.countDocuments()
603
```

## Остановка контейнера
```
$ docker-compose down
```

## * Использование mongo-perf

Т.к. новые версии mongo сильно отличаются от тестовых сценариев mongo-perf, то пробуем запустить его на старой версии mongodb (5.0)
```
$ git clone https://github.com/mongodb/mongo-perf.git
$ cd mongo-perf
// создаем docker-сеть
$ docker network create mp-net
// запускаем mongodb 5.0
$ docker run -d --name mp-mongo --network mp-net -p 27017:27017 mongo:5.0.8
// собираем образ mongo-perf
$ docker build -t mongo-perf .
// запускаем тесты
$ docker run --rm --network mp-net mongo-perf \
  -f testcases/simple_insert.js \
  -t 1 2 \
  --trialTime 10 \
  --host mp-mongo
```

**Видим результаты выполнения тестов (MacBook Pro M4)**

Количество потоков | Среднее количество операций в секунду
```
1       18744.12465507652
2       37616.3395034582
Insert.EmptyCapped
1       18313.983658645302
2       70504.83078046805
Insert.EmptyCapped.SeqIntID
1       18253.908431351105
2       68210.48974519352
Insert.JustID
1       19231.480395016144
2       37219.60653564518
Insert.IntVector
1       9966.246342120774
2       14741.46096893628
Insert.SeqIntID.Indexed
1       19161.672696677826
2       35828.80097614566
Insert.IntIDUpsert
1       17982.806567383275
2       31830.4774301641
Insert.JustNum
1       19200.420462929203
2       38126.246235055674
Insert.JustNumIndexed
1       19167.12981230652
2       35850.49336389931
InsertIndexedStringsSimpleCollation
1       18376.707658776308
2       33463.52565198653
InsertIndexedStringsNonSimpleCollation
1       17699.424618277884
2       32166.87552495699
Insert.UniqueIndex
1       18276.652798168627
2       31800.218056009577
Insert.UniqueIndexCompound
1       18212.97097358662
2       32526.56583747092
Insert.UniqueIndexCompoundReverse
1       18565.768079520345
2       32034.636274837376
Insert.LargeDocVector
1       4769.145320903332
2       9394.62828407769
Finished Testing.
```

**Полные результаты тестов с одним потоком**
```
$ docker run --rm --network mp-net mongo-perf \
  -f testcases/simple_insert.js \
  -t 1\
  --tsvSummary True \
  --host mp-mongo


name                                    variant      thread_count    ops_per_sec(mean)    ops_per_sec(median)    count    stdev
--------------------------------------  ---------  --------------  -------------------  ---------------------  -------  -------
Insert.Empty                                                    1           20682.6671             20682.6671        1        0
Insert.EmptyCapped                                              1           18439.5286             18439.5286        1        0
Insert.EmptyCapped.SeqIntID                                     1           18234.2182             18234.2182        1        0
Insert.JustID                                                   1           19525.7964             19525.7964        1        0
Insert.IntVector                                                1            9810.3801              9810.3801        1        0
Insert.SeqIntID.Indexed                                         1           19313.9202             19313.9202        1        0
Insert.IntIDUpsert                                              1           18198.5066             18198.5066        1        0
Insert.JustNum                                                  1           19366.0709             19366.0709        1        0
Insert.JustNumIndexed                                           1           19336.9818             19336.9818        1        0
InsertIndexedStringsSimpleCollation                             1           19279.9566             19279.9566        1        0
InsertIndexedStringsNonSimpleCollation                          1           18166.4667             18166.4667        1        0
Insert.UniqueIndex                                              1           18432.2526             18432.2526        1        0
Insert.UniqueIndexCompound                                      1           17178.0751             17178.0751        1        0
Insert.UniqueIndexCompoundReverse                               1           17301.2483             17301.2483        1        0
Insert.LargeDocVector                                           1            5412.7556              5412.7556        1        0
```
** Удаляем контейнеры и сеть
```
$ docker stop mp-mongo
$ docker rm -f mp-mongo
$ docker network rm mp-net
```
