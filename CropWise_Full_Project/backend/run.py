from cropwise import create_app

app = create_app()

if __name__ == "__main__":
    print("Starting CropWise backend...")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )