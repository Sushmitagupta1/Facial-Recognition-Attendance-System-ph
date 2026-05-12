# Facial-Recognition-Attendance-System-ph
Here’s a professional GitHub project description based on your Face Recognition + Machine Learning project.

# Face Recognition System using OpenCV and Machine Learning

This project is a Face Recognition System developed using Python, OpenCV, NumPy, Pandas, and Scikit-learn. The main objective of this project is to detect and recognize human faces using machine learning techniques.

The project starts with data collection using the OpenCV live camera. Face images are captured in real time and detected using facial coordinates (x, y, w, h). The detected face images are then stored and converted into NumPy arrays for further processing.

Data preprocessing techniques such as data cleaning, EDA (Exploratory Data Analysis), feature selection, and feature engineering are applied to improve model performance. The images are flattened into 1D arrays because machine learning models work with numerical data.

The dataset is divided into training and testing data using train_test_split(). Standardization is performed using Z-score normalization to balance feature values. After preprocessing, the K-Nearest Neighbors (KNN) algorithm from Scikit-learn is used to train the face recognition model.

Finally, the model accuracy is evaluated, and the trained model can be stored for future predictions.

## Technologies Used

* Python
* OpenCV
* NumPy
* Pandas
* Matplotlib
* Seaborn
* Scikit-learn

## Features

* Real-time face detection
* Live webcam capture
* Data preprocessing and cleaning
* Feature engineering
* Machine learning model training
* Face recognition using KNN
* Accuracy evaluation

## Applications

* Attendance systems
* Security systems
* Smart surveillance
* Identity verification
