import subprocess
import sys

def main():
    print("Welcome to the Testing Agent!")
    print("Select a workflow to launch:")
    print("1. Ingest Swagger/Context to Vector DB")
    print("2. Generate Test Cases")
    print("0. Exit")
    try:
        choice = input("Enter your choice (1/2/0): ").strip()
    except EOFError:
        print("\nNon-interactive environment detected. To run a workflow, use:")
        print("  streamlit run workflows/ingest_to_vector_db.py")
        print("  streamlit run workflows/generate_test_cases.py")
        sys.exit(0)
    if choice == "1":
        subprocess.run([sys.executable, "-m", "streamlit", "run", "workflows/ingest_to_vector_db.py"])
    elif choice == "2":
        subprocess.run([sys.executable, "-m", "streamlit", "run", "workflows/generate_test_cases.py"])
    elif choice == "0":
        print("Exiting.")
    else:
        print("Invalid choice. Exiting.")

if __name__ == "__main__":
    main()
