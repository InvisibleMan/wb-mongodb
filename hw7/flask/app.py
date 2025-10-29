from flask import Flask
import pymongo
import os

client = pymongo.MongoClient(os.environ.get("MONGO_URI"))
coll = client.test.goods

app = Flask(__name__)


@app.route('/')
def getSampleDocument():
    return str(list(coll.aggregate([{'$sample': {'size': 3}}])))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5500)
