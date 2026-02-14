# Blurz Routine

Blurz Routine is a comprehensive routine management system designed to help users organize their daily tasks and routines efficiently. The project consists of a powerful backend server and two variations of a mobile application to cater to different usage scenarios.

## Project Structure

This repository is organized into three main components:

- **`server/`**: The backend API built with Python and FastAPI. It handles user authentication, data synchronization, and serves as the central source of truth for the connected mobile app.
- **`mobile/`**: A React Native (Expo) application that relies on the `server` back-end for data persistence and authentication.
- **`mobile_standalone/`**: A fully offline-capable React Native (Expo) application that uses a local SQLite database for storage, allowing users to manage routines without an internet connection.

## Tech Stack

### Backend (`server/`)
- **Framework**: FastAPI (Python)
- **Database**: SQLModel (SQLAlchemy + Pydantic)
- **Caching**: Redis
- **Task Queue**: Celery (for background tasks)
- **Authentication**: JWT (JSON Web Tokens)

### Mobile (`mobile/` & `mobile_standalone/`)
- **Framework**: React Native with Expo
- **Language**: TypeScript
- **Navigation**: React Navigation
- **Styling**: Custom components with global font system
- **Storage**:
    - `mobile`: API calls via Axios
    - `mobile_standalone`: Expo SQLite (Local Database)

## Setup Instructions

### 1. Server Setup
Required for the `mobile` (connected) version.

1.  Navigate to the server directory:
    ```bash
    cd server
    ```
2.  Create a virtual environment:
    ```bash
    python -m venv .venv
    ```
3.  Activate the virtual environment:
    - Windows: `.venv\Scripts\activate`
    - Mac/Linux: `source .venv/bin/activate`
4.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
5.  Set up environment variables in a `.env` file (refer to `.env.example` if available).
6.  Start the server:
    ```bash
    uvicorn main:app --reload
    ```
    The API will be available at `http://localhost:8000`.

### 2. Mobile App (Server-Connected) Setup
Located in the `mobile/` directory.

1.  Navigate to the mobile directory:
    ```bash
    cd mobile
    ```
2.  Install dependencies:
    ```bash
    npm install
    # or
    yarn install
    ```
3.  Configure the API URL in your environment files or configuration constants to point to your running server (e.g., `http://YOUR_IP_ADDRESS:8000`).
4.  Start the app:
    ```bash
    npx expo start
    ```
    Once the development server is running, you can:
    - **Run on Android**: Press `a` (requires Android Studio/Emulator or a compiled APK) or scan the QR code with the Expo Go app (Android).
    - **Run on iOS**: Press `i` (requires Xcode/Simulator) or scan the QR code with the Expo Go app (iOS).
    - **Run on Web**: Press `w`.

### 3. Mobile App (Standalone) Setup
Located in the `mobile_standalone/` directory. No server connection required.

1.  Navigate to the standalone mobile directory:
    ```bash
    cd mobile_standalone
    ```
2.  Install dependencies:
    ```bash
    npm install
    # or
    yarn install
    ```
3.  Start the app:
    ```bash
    npx expo start
    ```
    Once the development server is running, you can:
    - **Run on Android**: Press `a` (requires Android Studio/Emulator or a compiled APK) or scan the QR code with the Expo Go app (Android).
    - **Run on iOS**: Press `i` (requires Xcode/Simulator) or scan the QR code with the Expo Go app (iOS).
    - **Run on Web**: Press `w`.

## Contributing
1.  Fork the repository.
2.  Create a feature branch (`git checkout -b feature/NewFeature`).
3.  Commit your changes.
4.  Push to the branch.
5.  Open a Pull Request.
