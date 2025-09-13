from semantic_router import SimpleSemanticRouter

routes = [
        {
            "name": "faq",
            "utterances": [
                "What is the return policy of the products?",
                "Do I get discount with the HDFC credit card?",
                "How can I track my order?",
                "What payment methods are accepted?",
                "How long does it take to process a refund?"
            ],
        },
        {
            "name": "product",
            "utterances": [
                "I want to buy nike shoes that have 50% discount.",
                "Are there any shoes under Rs. 3000?",
                "Do you have formal shoes in size 9?",
                "Are there any Puma shoes on sale?",
                "What is the price of puma running shoes?",
            ],
        },
    ]

router = SimpleSemanticRouter(routes)

if __name__ == '__main__':
    queries = [
        "What is your policy on defective product?",
        "Pink Puma shoes in price range 5000 to 1000",
        "Tell me how to track my order",
        "how are you?",
    ]

    for q in queries:
        route, score = router.route(q)
        print(f"Query: '{q}'\n Routed to: {route} with score: {score:.4f}\n")