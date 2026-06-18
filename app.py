from flask import Flask, render_template, request, redirect, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
import datetime
import random
import string
import os
app = Flask(__name__)
app.secret_key = "secret123"

# ================= CONFIG =================

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'postgresql://postgres.stuapjjuuyvezhxwwtda:[nguyenduongchidung]@aws-1-ap-southeast-2.pooler.supabase.com:6543/postgres?pgbouncer=true'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)
def generate_school_code():

    while True:

        code = ''.join(
            random.choices(
                string.ascii_uppercase + string.digits,
                k=7
            )
        )

        check = School.query.filter_by(
            code=code
        ).first()

        if not check:
            return code

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ================= MODELS =================


class School(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(200))

    address = db.Column(db.String(300))

    code = db.Column(db.String(20), unique=True)


class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

    full_name = db.Column(db.String(200))

    # student / librarian / admin
    role = db.Column(db.String(20), default="student")

    school_id = db.Column(db.Integer)

    avatar = db.Column(
        db.String(200),
        default="default.png"
    )

    is_active = db.Column(
        db.Boolean,
        default=True
    )

    badge = db.Column(
        db.String(100),
        default="📖 Người mới"
    )

    total_books_read = db.Column(
        db.Integer,
        default=0
    )

    def update_badge(self):

        if self.total_books_read >= 100:
            self.badge = "👑 Huyền thoại đọc sách"

        elif self.total_books_read >= 50:
            self.badge = "🏆 Bậc thầy đọc sách"

        elif self.total_books_read >= 20:
            self.badge = "🥇 Nhà đọc sách"

        elif self.total_books_read >= 10:
            self.badge = "📚 Mọt sách"

        elif self.total_books_read >= 5:
            self.badge = "⭐ Người yêu sách"

        else:
            self.badge = "📖 Người mới"
class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200))
    author = db.Column(db.String(200))
    category = db.Column(db.String(100))
    description = db.Column(db.String(500))

    quantity = db.Column(db.Integer, default=0)

    # đang mượn
    borrowed = db.Column(db.Integer, default=0, nullable=False)

    # tổng lượt mượn (ranking)
    borrow_count = db.Column(db.Integer, default=0, nullable=False)

    image = db.Column(db.String(200))
    school_id = db.Column(db.Integer)

    price = db.Column(db.Integer)

class Borrow(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer)

    user = db.Column(db.String(200))

    book_id = db.Column(db.Integer)

    book = db.Column(db.String(200))

    borrow_date = db.Column(db.String(50))

    return_date = db.Column(db.String(50))

    status = db.Column(db.String(50))

    remind_count = db.Column(db.Integer, default=0)


class Review(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer)

    book_id = db.Column(db.Integer)

    rating = db.Column(db.Integer)

    comment = db.Column(db.String(300))
#======
    # ================= SCHOOL INFO =================

@app.context_processor
def school_data():

    school_name = ""
    school_code = ""

    if 'user_id' in session:

        user = User.query.get(session['user_id'])

        if user and user.school_id:

            school = School.query.get(user.school_id)

            if school:
                school_name = school.name
                school_code = school.code

    return dict(
        school_name=school_name,
        school_code=school_code
    )
#============ TẠO MÃ TRƯỜNG=========
def generate_school_code():

    while True:

        code = ''.join(
            random.choices(
                string.ascii_uppercase + string.digits,
                k=7
            )
        )

        check = School.query.filter_by(code=code).first()

        if not check:
            return code
# ================= INIT =================
def init_admin():
    admin = User.query.filter_by(username="admin").first()

    if not admin:
        admin = User(
            username="admin",
            password="123",
            full_name="Administrator",
            role="admin"
        )
        db.session.add(admin)
        db.session.commit()

with app.app_context():
    db.create_all()
    init_admin()
# ================= CREATE SCHOOL =================

@app.route('/create_school', methods=['GET', 'POST'])
def create_school():

    if session.get('role') != 'teacher':
        return redirect('/')

    if request.method == 'POST':

        name = request.form['name']
        address = request.form['address']

        code = generate_school_code()

        school = School(
            name=name,
            address=address,
            code=code
        )

        db.session.add(school)
        db.session.commit()

        user = User.query.get(session['user_id'])

        user.school_id = school.id

        db.session.commit()

        flash(f"Tạo trường thành công. Mã code: {code}")

        return redirect('/teacher')

    return render_template('create_school.html')

# ================= HOME =================

@app.route('/')
def home():

    if 'user_id' not in session:
        return redirect('/login')

    role = session.get('role')

    if role == 'admin':
        return redirect('/admin')

    elif role == 'teacher':
        return redirect('/teacher')

    return redirect('/student')


# ================= LOGIN =================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(
            username=username
        ).first()

        if user and user.password == password:

            session['user_id'] = user.id
            session['role'] = user.role
            session['name'] = user.full_name
            session['avatar'] = user.avatar

            return redirect('/')

        flash("Sai tài khoản hoặc mật khẩu")

    return render_template('login.html')

# =================DANH HIỆU ==============
def update_badge(user_id):

    count = Borrow.query.filter_by(
        user_id=user_id,
        status="Đã trả"
    ).count()

    user = User.query.get(user_id)

    if count >= 100:
        user.badge = "👑 Huyền thoại đọc sách"

    elif count >= 50:
        user.badge = "🏆 Đại sứ tri thức"

    elif count >= 30:
        user.badge = "🥇 Nhà đọc sách"

    elif count >= 20:
        user.badge = "🥈 Học giả"

    elif count >= 10:
        user.badge = "🥉 Ham học hỏi"

    elif count >= 5:
        user.badge = "📚 Mọt sách"

    else:
        user.badge = "📖 Người mới"

    db.session.commit()
# ================= REGISTER =================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']

        check = User.query.filter_by(
            username=username
        ).first()

        if check:
            flash("Tên tài khoản đã tồn tại")
            return redirect('/register')

        role = request.form['role']

        school_id = None

        # học sinh nhập code
        if role == "student":

            code = request.form['school_code']

            school = School.query.filter_by(
                code=code
            ).first()

            if not school:

                flash("Mã trường không đúng")
                return redirect('/register')

            school_id = school.id

        new_user = User(

            username=username,

            password=request.form['password'],

            full_name=request.form['full_name'],

            role=role,

            school_id=school_id
        )

        db.session.add(new_user)
        db.session.commit()

        flash("Đăng ký thành công")

        return redirect('/login')

    return render_template('register.html')

# ================= LOGOUT =================

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')



# ================= ADMIN =================

@app.route('/admin')
def admin():

    if session.get('role') != 'admin':
        return redirect('/')

    users = User.query.filter(
        User.role != 'admin'
    ).all()

    total_users = User.query.filter(
        User.role != 'admin'
    ).count()

    total_students = User.query.filter_by(
        role='student'
    ).count()

    total_teachers = User.query.filter_by(
        role='teacher'
    ).count()

    return render_template(
        'admin.html',
        users=users,
        total_users=total_users,
        total_students=total_students,
        total_teachers=total_teachers
    )


# ================= DELETE USER =================

@app.route('/delete_user/<int:id>')
def delete_user(id):

    if session.get('role') != 'admin':
        return redirect('/')

    user = db.session.get(User, id)

    if not user:
        flash("Không tìm thấy tài khoản")
        return redirect('/admin')

    if user.role == 'admin':
        flash("Không thể xoá admin")
        return redirect('/admin')

    # xoá borrow
    borrows = Borrow.query.filter_by(
        user_id=user.id
    ).all()

    for b in borrows:
        db.session.delete(b)

    # xoá review
    reviews = Review.query.filter_by(
        user_id=user.id
    ).all()

    for r in reviews:
        db.session.delete(r)

    db.session.delete(user)

    db.session.commit()

    flash("Đã xoá tài khoản")

    return redirect('/admin')


# ================= CHANGE PASSWORD =================

@app.route('/change_password/<int:id>', methods=['POST'])
def change_password(id):

    if session.get('role') != 'admin':
        return redirect('/')

    user = db.session.get(User, id)

    if not user:
        flash("Không tìm thấy tài khoản")
        return redirect('/admin')

    new_password = request.form['new_password']

    if len(new_password) < 3:
        flash("Mật khẩu quá ngắn")
        return redirect('/admin')

    user.password = new_password

    db.session.commit()

    flash("Đổi mật khẩu thành công")

    return redirect('/admin')




# ================= STUDENT =================
@app.route('/student')
def student():

    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(session['user_id'])

    if not user:
        session.clear()
        return redirect('/login')

    school = School.query.get(user.school_id)

    books = Book.query.filter_by(
        school_id=user.school_id
    ).all()

    notify = Borrow.query.filter_by(
        user_id=user.id,
        status="Nhắc trả!"
    ).count()

    borrows = Borrow.query.filter(
        Borrow.user_id == user.id,
        Borrow.status != "Đã trả"
    ).all()

    return render_template(
        'student.html',
        books=books,
        notify=notify,
        borrows=borrows,
        school=school,
        user=user
    )


# ================= TEACHER =================
from collections import Counter
@app.route('/teacher')
def teacher():

    if 'user_id' not in session:
        return redirect('/login')

    
    user = User.query.get(session.get('user_id'))

    if not user:
        session.clear()
        return redirect('/login')
    school = School.query.get(user.school_id)

    books = Book.query.filter_by(
        school_id=user.school_id
    ).all()

    student_ids = db.session.query(User.id).filter_by(
        school_id=user.school_id,
        role='student'
    )

    borrows = Borrow.query.filter(
        Borrow.user_id.in_(student_ids)
    ).all()
    # ===== THỐNG KÊ =====

    total_books = len(books)

    total_students = User.query.filter_by(
        school_id=user.school_id,
        role='student'
    ).count()

    pending = Borrow.query.filter(
        Borrow.user_id.in_(student_ids),
        Borrow.status == "Chờ duyệt"
    ).count()

    borrowing = Borrow.query.filter(
        Borrow.user_id.in_(student_ids),
        Borrow.status == "Đang mượn"
    ).count()

    returned = Borrow.query.filter(
        Borrow.user_id.in_(student_ids),
        Borrow.status == "Đã trả"
    ).count()

    top_book = Book.query.filter_by(
        school_id=user.school_id
    ).order_by(
        Book.borrow_count.desc()
    ).first()
    categories = []

    for book in books:
        categories.append(book.category)

    category_stats = Counter(categories)

    chart_labels = list(category_stats.keys())
    chart_values = list(category_stats.values())
    return render_template(
        'teacher.html',
        books=books,
        borrows=borrows,
        school=school,
        total_books=total_books,
        total_students=total_students,
        pending=pending,
        borrowing=borrowing,
        returned=returned,
        top_book=top_book,
        chart_labels=chart_labels,
        chart_values=chart_values
    )
# ================= PROFILE =================
@app.route('/profile')
def profile():

    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(session['user_id'])

    if not user:
        session.clear()
        return redirect('/login')

    school = School.query.get(user.school_id)

    borrows = Borrow.query.filter(
        Borrow.user_id == user.id,
        Borrow.status != "Đã trả"
    ).all()

    return render_template(
        'profile.html',
        user=user,
        school=school,
        borrows=borrows
    )
# ================= VIEW USER =================

@app.route('/user/<int:id>')
def view_user(id):

    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(id)

    if not user:
        flash("Không tìm thấy tài khoản")
        return redirect('/')

    school = None

    if user.school_id:
        school = School.query.get(user.school_id)

    borrows = Borrow.query.filter(
        Borrow.user_id == user.id,
        Borrow.status != "Đã trả"
    ).all()

    return render_template(
        'view_user.html',
        user=user,
        school=school,
        borrows=borrows
    )


# ================= STUDENTS =================

@app.route('/students')
def students():

    if 'user_id' not in session:
        return redirect('/login')

    user = db.session.get(User, session['user_id'])

    students = User.query.filter_by(
        school_id=user.school_id,
        role='student' 
    ).all()

    return render_template(
        'students.html',
        students=students
    )


# ================= SEARCH USER =================
@app.route('/search_user')
def search_user():

    if 'user_id' not in session:
        return redirect('/login')

    keyword = request.args.get('q', '')

    users = []

    if keyword:

        users = User.query.filter(
            (User.full_name.contains(keyword)) |
            (User.username.contains(keyword))
        ).all()

    schools = {}

    for u in users:

        school = School.query.get(u.school_id)

        if school:
            schools[u.id] = school.name
        else:
            schools[u.id] = "Chưa tham gia trường"

    return render_template(
        'search_user.html',
        users=users,
        keyword=keyword,
        schools=schools
    )


# ================= UPLOAD AVATAR =================

@app.route('/upload_avatar', methods=['POST'])
def upload_avatar():

    if 'user_id' not in session:
        return redirect('/login')

    user = db.session.get(User, session['user_id'])

    file = request.files.get('avatar')

    if file and file.filename:

        filename = str(datetime.datetime.now().timestamp()) + "_" + file.filename

        file.save(
            os.path.join(
                app.config['UPLOAD_FOLDER'],
                filename
            )
        )

        user.avatar = filename

        session['avatar'] = filename

        db.session.commit()

        flash("Cập nhật avatar thành công")

    return redirect('/profile')


# ================= ADD BOOK =================

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():

    if session.get('role') != 'teacher':
        return redirect('/')

    user = db.session.get(User, session['user_id'])

    if request.method == 'POST':

        file = request.files.get('image')

        filename = None

        if file and file.filename:

            filename = str(datetime.datetime.now().timestamp()) + "_" + file.filename

            file.save(
                os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    filename
                )
            )

        new_book = Book(

            title=request.form['title'],

            author=request.form['author'],

            category=request.form['category'],

            description=request.form['description'],

            quantity=int(request.form['quantity']),

            borrowed=0,

            image=filename,

            school_id=user.school_id,

            price=int(request.form.get('price') or 0)
        )

        db.session.add(new_book)
        db.session.commit()

        flash("Thêm sách thành công")

        return redirect('/teacher')

    return render_template('add_book.html')


# ================= BOOK DETAIL =================

@app.route('/book/<int:id>')
def book_detail(id):

    book = db.session.get(Book, id)

    reviews = Review.query.filter_by(
        book_id=id
    ).all()

    data = []

    for r in reviews:

        u = db.session.get(User, r.user_id)

        data.append({
            "name": u.full_name,
            "rating": r.rating,
            "comment": r.comment
        })

    return render_template(
        'book_detail.html',
        book=book,
        reviews=data
    )


# ================= BORROW =================

@app.route('/borrow/<int:id>', methods=['GET', 'POST'])
def borrow(id):

    if 'user_id' not in session:
        return redirect('/login')

    if request.method == "GET":
        return redirect('/book/' + str(id))

    user = db.session.get(User, session['user_id'])

    book = db.session.get(Book, id)

    remain = book.quantity - book.borrowed

    if remain <= 0:
        flash("Sách đã hết")
        return redirect('/book/' + str(id))

    old = Borrow.query.filter_by(
        user_id=user.id,
        book_id=book.id
    ).filter(
        Borrow.status != "Đã trả"
    ).first()

    if old:
        flash("Bạn đã gửi yêu cầu rồi")
        return redirect('/book/' + str(id))

    new_borrow = Borrow(

        user_id=user.id,

        user=user.full_name,

        book_id=book.id,

        book=book.title,

        borrow_date=str(datetime.date.today()),

        return_date=request.form['return_date'],

        status="Chờ xử lí",

        remind_count=0
    )

    db.session.add(new_borrow)

    db.session.commit()

    flash("Đã gửi yêu cầu mượn")

    return redirect('/book/' + str(id))


# ================= APPROVE =================
@app.route('/approve/<int:id>')
def approve(id):

    b = db.session.get(Borrow, id)
    if not b:
        return redirect('/teacher')

    book = db.session.get(Book, b.book_id)

    remain = book.quantity - book.borrowed

    if remain <= 0:
        flash("Hết sách")
        return redirect('/teacher')

    b.status = "Đang mượn"

    book.borrowed += 1
    book.borrow_count += 1   # 🔥 chỉ tăng, KHÔNG giảm bao giờ
    print("BORROWED:", book.borrowed)
    print("BORROW COUNT:", book.borrow_count)
    db.session.commit()

    flash("Đã duyệt")
    return redirect('/teacher')

# ================= REJECT =================

@app.route('/reject/<int:id>')
def reject(id):

    b = db.session.get(Borrow, id)

    if b:
        b.status = "Từ chối"
        db.session.commit()

    return redirect('/teacher')


# ================= RETURN =================
@app.route('/return/<int:id>')
def return_book(id):

    borrow = db.session.get(Borrow, id)
    if not borrow:
        return redirect('/teacher')

    book = db.session.get(Book, borrow.book_id)

    if book.borrowed > 0:
        book.borrowed -= 1

    borrow.status = "Đã trả"
    print("AFTER RETURN")
    print("BORROWED:", book.borrowed)
    print("BORROW COUNT:", book.borrow_count)

    db.session.commit()

    update_badge(borrow.user_id)

    flash("Đã trả sách")
    return redirect('/teacher')
# ================= REMIND =================

@app.route('/remind/<int:id>')
def remind(id):

    if session.get('role') != 'teacher':
        return redirect('/')

    borrow = Borrow.query.get(id)

    if not borrow:
        flash("Không tìm thấy phiếu mượn")
        return redirect('/teacher')

    # chỉ nhắc khi đang mượn
    if borrow.status == "Đang mượn":

        borrow.status = "Nhắc trả!"

        borrow.remind_count += 1

        db.session.commit()

        flash(
            f"Đã nhắc trả sách ({borrow.remind_count} lần)"
        )

    elif borrow.status == "Nhắc trả!":

        borrow.remind_count += 1

        db.session.commit()

        flash(
            f"Đã nhắc trả sách ({borrow.remind_count} lần)"
        )

    else:

        flash("Không thể nhắc trả cho trạng thái này")

    return redirect('/teacher')
# ============== DỌN DẸP ============
@app.route('/delete_borrow/<int:id>')
def delete_borrow(id):

    borrow = Borrow.query.get_or_404(id)

    db.session.delete(borrow)
    db.session.commit()

    return redirect(request.referrer or '/teacher')
# ================= REVIEW =================

@app.route('/review/<int:book_id>', methods=['POST'])
def review(book_id):

    new_review = Review(

        user_id=session['user_id'],

        book_id=book_id,

        rating=int(request.form['rating']),

        comment=request.form['comment']
    )

    db.session.add(new_review)

    db.session.commit()

    flash("Đã gửi đánh giá")

    return redirect('/book/' + str(book_id))
# ================== ĐỘC GIẢ ===================
@app.route('/ranking_readers')
def ranking_readers():

    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(session['user_id'])

    students = User.query.filter_by(
        school_id=user.school_id,
        role='student'
    ).all()

    ranking = []

    for s in students:

        total = Borrow.query.filter_by(
            user_id=s.id,
            status="Đã trả"
        ).count()

        ranking.append((s, total))

    ranking.sort(
        key=lambda x: x[1],
        reverse=True
    )

    return render_template(
        'ranking_readers.html',
        ranking=ranking[:10]
    )
# ================ XẾP HẠNG ===========================
@app.route('/ranking_books')
def ranking_books():

    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(session['user_id'])

    books = Book.query.filter_by(
        school_id=user.school_id
    ).order_by(
        Book.borrow_count.desc()
    ).limit(10).all()

    return render_template(
        'ranking_books.html',
        books=books
    )
# ================= API SEARCH BOOK =================

@app.route('/api/search_book')
def api_search_book():

    keyword = request.args.get('q', '')

    books = Book.query.filter(
        (Book.title.contains(keyword)) |
        (Book.author.contains(keyword)) |
        (Book.category.contains(keyword))
    ).all()

    data = []

    for b in books:

        data.append({

            "id": b.id,

            "title": b.title,

            "author": b.author,

            "image": b.image if b.image else "default.png",

            "quantity": b.quantity,

            "borrowed": b.borrowed
        })

    return jsonify(data)


# ================= NOTIFY =================

@app.route('/api/notify')
def api_notify():

    if 'user_id' not in session:
        return jsonify({"count": 0})

    count = Borrow.query.filter_by(
        user_id=session['user_id'],
        status="Nhắc trả!"
    ).count()

    return jsonify({
        "count": count
    })


# ================= RUN =================

if __name__ == '__main__':
    app.run(debug=True)
