// Query 1: Rank boroughs by number of injured persons
db.borough_statistics.find(
    {},
    {_id: 0, borough: 1, injured: 1}
).sort({injured: -1});

// Index: unique borough identifier
db.borough_statistics.createIndex(
    {borough: 1},
    {unique: true}
);
