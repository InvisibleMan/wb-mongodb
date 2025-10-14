# ДЗ 4

## Запуск mongodb и подлючение
Используется [docker-compose.yml](./docker-compose.yml) файл из репозитория

```
$ docker-compose up -d
```

## Собираем реплику конфига
```
$ docker exec -it configs1 mongosh --port 27001

$ rs.initiate({"_id" : "RScfg", configsvr: true, members : [{"_id" : 0, priority : 3, host : "configs1:27001"},{"_id" : 1, host : "configs2:27002"},{"_id" : 2, host : "configs3:27003"}]})

$ rs.status()
```

## Собираем реплику RS1
```
$ docker exec -it shard1s1 mongosh --port 27011

$ rs.initiate({"_id" : "RS1", members : [{"_id" : 0, host : "shard1s1:27011"},{"_id" : 1, host : "shard1s2:27012"},{"_id" : 2, host : "shard1s3:27013"}]})

$ rs.status()
```

## Собираем реплику RS2
```
$ docker exec -it shard2s1 mongosh --port 27021

$ rs.initiate({"_id" : "RS2", members : [{"_id" : 0, host : "shard2s1:27021"},{"_id" : 1, host : "shard2s2:27022"},{"_id" : 2, host : "shard2s3:27023"}]})

$ rs.status()
```

## Собираем реплику RS3
```
$ docker exec -it shard3s1 mongosh --port 27031

$ rs.initiate({"_id" : "RS3", members : [{"_id" : 0, host : "shard3s1:27031"},{"_id" : 1, host : "shard3s2:27032"},{"_id" : 2, host : "shard3s3:27033"}]})

$ rs.status()
```


## Собираем кластер
```
$ docker exec -it mongos1 mongosh --port 27000
$ sh.addShard("RS1/shard1s1:27011,shard1s2:27012,shard1s3:27013")
$ sh.addShard("RS2/shard2s1:27021,shard2s2:27022,shard2s3:27023")
$ sh.addShard("RS3/shard3s1:27031,shard3s2:27032,shard3s3:27033")

$ sh.status()
```


## Восстанавливаем бэкап stocks (в репозитории должен быть файл hw4/stocks/values.bson)
```
$ docker exec -it mongos1 mongorestore --db stocks --port 27000 /var/data/stocks/values.bson
```

## Проверяем что данные на месте
```
$ docker exec -it mongos1 mongosh --port 27000
$ use stocks
$ db.values.count()
$ db.values.find().limit(10)
```

## Включаем шардинг для базы и коллекции
```
$ db.values.createIndex({stock_symbol: 1})
$ db.values.getIndexes()
$ sh.enableSharding("stocks")
$ sh.shardCollection("stocks.values", {stock_symbol: 1})
```

## Использование запроса mapReduce и его анализ
```
// запрос 1
$ db.values.explain().mapReduce(
    function() {
      if (this.open - this.close > 100) {
          emit(this.stock_symbol, { count: 1 });
      }
    },
    function(key, values) {
      var result = {count: 0}
      values.forEach(function(value) {
        result.count += value.count
      })
      return result;
    },
    {
       out: { inline: 1 }
    }
  ) 

// запрос 2
$ db.values.explain().mapReduce(
    function() {
      if (this.open - this.close > 100) {
          emit(this._id, {
              stock_symbol: this.stock_symbol,
              open: this.open,
              close: this.close,
              date: this.date,
              difference: this.open - this.close
          })
      }
    },
    function(key, values) {
        return values[0]
    },
    {
       out: { inline: 1 }
    }
)
```

**Видим что запрос отправляется в каждый шард**
```
...
 shards: {
    RS3: {
      host: 'shard3s1:27031',
      explainVersion: '1',
      stages: [
...
```

## Остановка контейнера
```
$ docker-compose down
```
