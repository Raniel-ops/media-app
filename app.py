from flask import Flask, render_template, request, url_for, redirect
import os
from datetime import datetime

app = Flask(__name__)

UPLOAD_FOLDER = 'static/uploads'
TRASH_FOLDER = 'static/trash'

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['TRASH_FOLDER'] = TRASH_FOLDER

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'webm', 'mov'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(TRASH_FOLDER, exist_ok=True)


def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_file_type(filename):
    if filename.lower().endswith(('png', 'jpg', 'jpeg', 'gif')):
        return 'image'
    elif filename.lower().endswith(('mp4', 'webm', 'mov')):
        return 'video'
    return 'other'


@app.route('/')
def home():
    files = sorted(os.listdir(UPLOAD_FOLDER), reverse=True)

    file_data = []
    for file in files:
        file_data.append({
            'filename': file,
            'url': url_for('static', filename='uploads/' + file),
            'type': get_file_type(file)
        })

    return render_template('index.html', files=file_data)


@app.route('/trash')
def trash():
    files = sorted(os.listdir(TRASH_FOLDER), reverse=True)

    file_data = []
    for file in files:
        file_data.append({
            'filename': file,
            'url': url_for('static', filename='trash/' + file),
            'type': get_file_type(file)
        })

    return render_template('trash.html', files=file_data)


@app.route('/upload', methods=['POST'])
def upload():
    file = request.files.get('photo')

    if not file or file.filename == '':
        return redirect('/')

    if allowed_file(file.filename):
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"{timestamp}_{file.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

    return redirect('/')


@app.route('/delete/<filename>')
def delete_file(filename):
    source = os.path.join(UPLOAD_FOLDER, filename)
    destination = os.path.join(TRASH_FOLDER, filename)

    if os.path.exists(source):
        os.rename(source, destination)

    return redirect('/')


@app.route('/restore/<filename>')
def restore_file(filename):
    source = os.path.join(TRASH_FOLDER, filename)
    destination = os.path.join(UPLOAD_FOLDER, filename)

    if os.path.exists(source):
        os.rename(source, destination)

    return redirect('/trash')


@app.route('/permanent_delete/<filename>')
def permanent_delete(filename):
    file_path = os.path.join(TRASH_FOLDER, filename)

    if os.path.exists(file_path):
        os.remove(file_path)

    return redirect('/trash')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')