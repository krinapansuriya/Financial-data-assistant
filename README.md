# AI-Powered Financial Data Assistant

Welcome to your personal Financial Data Assistant! This application allows you to ask questions about your financial transactions in plain English and see the results on a user-friendly webpage.

---

## Part 1: Getting Your Computer Ready (One-Time Only)

Before you can use the project, you need to make sure you have Python installed.

### Step 1: Install Python

This project requires Python. If you don't have it, you can download it from the official website.

1.  Go to [python.org/downloads](https://www.python.org/downloads/).
2.  Download the latest version of Python.
3.  Run the installer. **Important:** On the first screen of the installer, make sure to check the box that says **"Add Python to PATH"** before clicking "Install Now". This will make the next steps much easier.

![Add Python to PATH](https://i.imgur.com/fN4Y3xT.png)

### Step 2: Download the Project Code

1.  Go to the GitHub page for this repository.
2.  Click the green **"<> Code"** button.
3.  Click **"Download ZIP"**.
4.  Find the downloaded ZIP file on your computer and **unzip it** into a location you can easily find, like your Desktop.

---

## Part 2: Setting Up the Project (One-Time Only)

Now we will set up the project itself. This involves running a few commands in a terminal.

### Step 1: Open the Command Prompt

This is a program that lets you type commands to your computer.

1.  Press the **Windows Key**.
2.  Type **`cmd`**.
3.  Click on **"Command Prompt"** when it appears.

### Step 2: Navigate to the Project Folder

1.  In the Command Prompt window, type `cd` followed by a space.
2.  Drag the unzipped project folder (the one named `financial-data-assistant`) from your file explorer directly into the Command Prompt window. The path to the folder will appear.
3.  Press **Enter**. Your prompt should now show that you are inside the project folder.

    *Example: `C:\Users\YourName\Desktop\financial-data-assistant>`*

### Step 3: Create a Virtual Environment

This creates a private, isolated space for our project's libraries so they don't interfere with other programs.

1.  Copy and paste the following command into the Command Prompt and press **Enter**:
    ```bash
    python -m venv .venv
    ```

### Step 4: Activate the Virtual Environment

This "turns on" the isolated space.

1.  Copy and paste the following command and press **Enter**:
    ```bash
    .venv\Scripts\activate
    ```
2.  You will know it worked because `(.venv)` will appear at the beginning of your command prompt line.

### Step 5: Install the Dependencies

This downloads the libraries our project needs into the virtual environment.

1.  Copy and paste the following command and press **Enter**:
    ```bash
    pip install -r requirements.txt
    ```
2.  You will see text and progress bars as the libraries are downloaded and installed. Wait for it to finish.

---

## Part 3: Preparing the Financial Data (One-Time Only)

This step generates the fake financial data and prepares it for searching.

1.  Make sure you are still in the same Command Prompt window with `(.venv)` showing.
2.  Copy and paste the following command and press **Enter**:
    ```bash
    python setup.py
    ```
3.  Wait for the script to finish. It will print messages about generating data and building the index.

---

## Part 4: Running the Financial Assistant

Now you are ready to start the application!

### Step 1: Start the Server

1.  In the same Command Prompt window (with `(.venv)` showing), copy and paste the following command and press **Enter**:
    ```bash
    python -m api.app
    ```
2.  The server is now running! You will see some text, including a line that says `* Running on http://127.0.0.1:5000`.
3.  **Important:** Leave this Command Prompt window open. Closing it will stop the server.

### Step 2: Open the Web Interface

1.  Open your favorite web browser (Chrome, Firefox, Edge, etc.).
2.  In the address bar, type the following and press **Enter**:
    ```
    http://127.0.0.1:5000
    ```

---

## Part 5: How to Use the Assistant

The webpage is simple to use:

1.  **Select a User:** Use the dropdown menu on the left to choose which user's data you want to query (`User 1` or `User 2`).
2.  **Ask a Question:** In the text box, type a question in plain English.
3.  **Get Results:** Click the "Ask" button. The results will appear below, including a summary, a pie chart, and a list of transactions.

### Example Questions to Ask

*   `Show my expenses last month`
*   `What did I spend on food in August`
*   `What was my biggest shopping expense`
*   `How much did I spend on travel`

---

## Troubleshooting

*   **Error: `python` is not recognized...**
    *   This means Python was not added to the PATH during installation. Please reinstall Python and make sure to check the "Add Python to PATH" box.
*   **Error: `ModuleNotFoundError`...**
    *   This means your virtual environment is not active. Make sure you see `(.venv)` at the start of your command prompt line. If not, run the activation command from Part 2, Step 4 again.
*   **Browser says "This site can’t be reached"...**
    *   This means your server is not running. Check the Command Prompt window from Part 4. If it's closed or shows an error, you need to restart the server.