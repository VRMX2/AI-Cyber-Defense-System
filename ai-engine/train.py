import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# Simulate some data for demonstration purposes
# Features: [src_port, dst_port, packet_length, protocol_num]
# Protocol: TCP=6, UDP=17, Other=0
# Label: 0 = Benign, 1 = Malicious

def generate_dummy_data(n_samples=1000):
    X = []
    y = []
    for _ in range(n_samples):
        is_attack = np.random.random() < 0.1 # 10% attack traffic
        
        if is_attack:
            # Simulate attack: High ports, small or very large packets
            src_port = np.random.randint(1024, 65535)
            dst_port = np.random.choice([80, 443, 22, 3389]) # Targeting common ports
            length = np.random.choice([np.random.randint(0, 10), np.random.randint(1000, 1500)])
            protocol = np.random.choice([6, 17])
            label = 1
        else:
            # Normal traffic
            src_port = np.random.randint(1024, 65535)
            dst_port = np.random.choice([80, 443, 8080, 53])
            length = np.random.randint(50, 1500)
            protocol = np.random.choice([6, 17])
            label = 0
            
        X.append([src_port, dst_port, length, protocol])
        y.append(label)
    
    return np.array(X), np.array(y)

if __name__ == "__main__":
    print("Generating dummy training data...")
    X, y = generate_dummy_data(5000)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training Random Forest model...")
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    
    print("Evaluating model...")
    y_pred = clf.predict(X_test)
    print(classification_report(y_test, y_pred))
    
    print("Saving model to model.joblib...")
    joblib.dump(clf, 'model.joblib')
    print("Done.")
