# AI-Vs-Real-Image-Detection-System# AI vs Real Image Detection System

A web app that checks whether an uploaded image is real or AI-generated. It uses a ResNet18 model pre-trained on ImageNet and fine-tuned for this task.

## Features
- User signup and login
- Image upload and prediction
- Scan history
- Admin dashboard

## Tech Stack
Python, PyTorch, Streamlit, SQLite

## How to Run
1. Download the trained model from **Releases**, name it `best_model.pth` and place it in the project folder.
2. Install the libraries:
```bash
pip install streamlit torch torchvision pillow numpy pandas
```
3. Start the app:
```bash
streamlit run Login.py
```
4. To open the admin dashboard, run:
```bash
streamlit run admin.py
```
