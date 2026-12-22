// The shop app: connect to MongoDB and count the orders. MONGO_URL says where MongoDB is.
const { MongoClient } = require("mongodb");
const url = process.env.MONGO_URL || "mongodb://127.0.0.1:27017";

async function main() {
  const client = new MongoClient(url);
  try {
    await client.connect();
    const orders = await client.db("shop").collection("orders").countDocuments();
    console.log(`Connected to ${url}: ${orders} orders`);
  } catch (err) {
    console.error(`${err.name}: ${err.message}`);
    process.exitCode = 1;
  } finally {
    await client.close();
  }
}
main();
