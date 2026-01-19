"""
Name: Jennifer henriquez
Date: 1/15/26
Class: SDC435 Advanced Dtabases
Assignment: 4.5 Performance Assesment: Python Application Accessing
            a Graph Database

"""

import json
from neo4j import GraphDatabase

# Connection information for local database
URI = "neo4j://localhost:7687"
AUTH = ("neo4j","password1")
driver = GraphDatabase.driver(URI, auth=AUTH)

print("Connecting to local Neo4j database")


#Loading Json data

def load_json(filename):
#Load NDJSON (one JSON object per line)......
    items = []
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items
#Allow the user to create their own node.........  
#Load reviews from JSON file
def insert_reviews_from_json(session, filename):
    reviews = load_json(filename)
    for item in reviews:
        session.run(
            """
            CREATE (r:Review {
                review_id: $review_id,
                product_id: $product_id,
                reviewer_id: $reviewer_id,
                stars: $stars,
                review_body: $review_body,
                review_title: $review_title,
                language: $language,
                product_category: $product_category
            })
            """,
            **item
        )
    print("All reviews loaded from JSON.")


#Creating review labeled nodes from the imported json data.....
  
def create_custom_node(session):
    label = input("What kind of node do you want to create? \n1. category \n2. product\n3. review\n4.reviewer: ").strip()
    name = input("Enter name of the new category: ").strip()

    if label.lower() == "review":
        content = input("Enter review content: ").strip()
        stars = int(input("Enter stars (1-5): ").strip())
        session.run(
            """
            CREATE (rv:Review {title: $title, content: $content, stars: $stars})
            """,
            title=name,
            content=content,
            stars=stars,
        )
    else:
        session.run(
            f"""
            CREATE (n:{label} {{name: $name}})
            """,
            name=name,
        )
    print("Node created.")

#Allow the user to create thier own relationship....
def create_custom_raltsh(session):
    print("1. Product -> Category")
    print("2. Product -> Review")
    choice = input("Choose relationship type (1 or 2): ").strip()

    if choice == "1":
        prod_name = input("Enter Product name: ").strip()
        categ_name = input("Enter Category name: ").strip()
        session.run(
            """
            MATCH (p:Product {name: $prod_name})
            MATCH (c:Category {name: $categ_name})
            MERGE (p)-[:IN_CATEGORY]->(c)
            """,
            prod_name=prod_name,
            categ_name=categ_name,
        )
        print("Relationship created.")
    elif choice == "2":
        prod_name = input("Enter Product name: ").strip()
        review_title = input("Enter Review title: ").strip()
        session.run(
            """
            MATCH (p:Product {name: $prod_name})
            MATCH (rv:Review {title: $review_title})
            MERGE (p)-[:HAS_REVIEW]->(rv)
            """,
            prod_name=prod_name,
            review_title=review_title,
        )
        print("Relationship created.")
    else:
        print("Invalid choice.")


#Allow the user to enter a category name and see count of Product nodes....

def count_products_in_categ(session):
    categ_name = input("Enter Category name: ").strip()
    result = session.run(
        """
        MATCH (c:Category {name: $categ_name})<-[:IN_CATEGORY]-(p:Product)
        RETURN count(p) AS product_count
        """,
        categ_name=categ_name,
    )
    record = result.single()
    count = record["product_count"] if record else 0
    print(f"Products in category '{categ_name}': {count}")

#Allow user to enter the reviewers name and see count of review node
def count_reviews_reviewer(session):
    reviewer_name = input("Enter Reviewer name: ").strip()
    result = session.run(
        """
        MATCH (r:Reviewer {name: $reviewer_name})-[:WROTE]->(rv:Review)
        RETURN count(rv) AS review_count
        """,
        reviewer_name=reviewer_name,
    )
    record = result.single()
    count = record["review_count"] if record else 0
    print(f"'{reviewer_name}'has written {count} reviews.")


#Allow user to enter to Category name and to delete the category desired....

def delete_category_name(session):
    categ_name = input("Enter Category name to delete: ").strip()
# Delete relationships first
    session.run(
        """
        MATCH (c:Category {name: $categ_name})<-[r]-()
        DELETE r
        """,
        categ_name=categ_name,
    )
    print("TestsCategory removed")
# Then delete the node
    session.run(
        """
        MATCH (c:Category {name: $categ_name})
        DELETE c
        """,
        categ_name=categ_name,
    )
    print(f"Category '{categ_name}' and its relationships deleted .")

#Delete All relationship in the graph
def delete_all_relatsh(session):
    session.run(
        """
        MATCH ()-[r]-()
        DELETE r
        """
    )
    print("All relationships deleted.")

#delete all node in graphs
def delete_nodes(session):
    session.run(
        """
        MATCH (n)
        DETACH DELETE n
        """
    )
    print("All nodes deleted.")


#Menu loop

def print_menu():
    print("\nType in a number and press enter to execute the menu option")
    print("1. Create node")
    print("2. Create relationship")
    print("3. Count products per category")
    print("4. Count reviews per reviewer")
    print("5. Delete a category ")
    print("6. Delete all relationships")
    print("7. Delete all nodes")
    print("8. Exit")


def main():
    with driver.session() as session:

# Automatically import JSON ONCE at startup
        insert_reviews_from_json(session, "dataset_en_dev.json")

        while True:
            print_menu()
            choice = input("Enter choice: ").strip()

            if choice == "1":
                create_custom_node(session)
            elif choice == "2":
                create_custom_raltsh(session)
            elif choice == "3":
                count_products_in_categ(session)
            elif choice == "4":
                count_reviews_reviewer(session)
            elif choice == "5":
                delete_category_name(session)
            elif choice == "6":
                delete_all_relatsh(session)
            elif choice == "7":
                delete_nodes(session)
            elif choice == "8":
                print("Exiting program.")
                break
            else:
                print("Invalid choice, try again...")


if __name__ == "__main__":
    main()
