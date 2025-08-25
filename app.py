from flask import Flask, render_template, request, jsonify
import pandas as pd
import os
from werkzeug.utils import secure_filename
import json

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
               
        try:
            df = pd.read_csv(filepath)
                       
            charts_data = {
                'pie': prepare_pie_data(df),
                'line': prepare_line_data(df),
                'doughnut': prepare_doughnut_data(df),
                'scatter': prepare_scatter_data(df),
                'bar': prepare_bar_data(df)
            }
            
            return jsonify(charts_data)
        except Exception as e:
            return jsonify({'error': str(e)}), 400
        finally:            
            if os.path.exists(filepath):
                os.remove(filepath)
    
    return jsonify({'error': 'Invalid file type'}), 400

def prepare_pie_data(df):
    
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
    if len(numeric_cols) == 0:
        return None
    
    column = numeric_cols[0]
    data = df[column].value_counts().head(10) 
    return {
        'labels': data.index.tolist(),
        'values': data.values.tolist()
    }

def prepare_line_data(df):
    
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
    if len(numeric_cols) < 2:
        return None
    
    x_col = numeric_cols[0]
    y_col = numeric_cols[1]
    return {
        'labels': df[x_col].tolist(),
        'values': df[y_col].tolist()
    }

def prepare_doughnut_data(df):
   
    categorical_cols = df.select_dtypes(include=['object']).columns
    if len(categorical_cols) == 0:
        return None
    
    column = categorical_cols[0]
    data = df[column].value_counts().head(10) 
    return {
        'labels': data.index.tolist(),
        'values': data.values.tolist()
    }

def prepare_scatter_data(df):
    
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
    if len(numeric_cols) < 2:
        return None
    
    x_col = numeric_cols[0]
    y_col = numeric_cols[1]
    return {
        'x': df[x_col].tolist(),
        'y': df[y_col].tolist()
    }

def prepare_bar_data(df):
    
    categorical_cols = df.select_dtypes(include=['object']).columns
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
    
    if len(categorical_cols) == 0 or len(numeric_cols) == 0:
        return None
    
    cat_col = categorical_cols[0]
    num_col = numeric_cols[0]
        
    data = df.groupby(cat_col)[num_col].sum().head(10)
    return {
        'labels': data.index.tolist(),
        'values': data.values.tolist()
    }

if __name__ == '__main__':
    app.run(debug=True) 