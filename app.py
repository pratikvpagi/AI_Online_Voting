from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
import re
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from time import time
from collections import defaultdict
from blockchain import voting_blockchain
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///voting_system.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = os.urandom(24)  # For production, use a fixed key stored securely
db = SQLAlchemy(app)

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')

# ========== DATABASE MODELS ==========
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Constituency(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    candidates = db.relationship('Candidate', backref='constituency', lazy=True)
    voters = db.relationship('Voter', backref='constituency', lazy=True)

class Candidate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    party = db.Column(db.String(100), nullable=False)
    votes = db.Column(db.Integer, default=0)
    constituency_id = db.Column(db.Integer, db.ForeignKey('constituency.id'), nullable=False)

class Voter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    voter_id = db.Column(db.String(50), unique=True, nullable=False)
    voted = db.Column(db.Boolean, default=False)
    constituency_id = db.Column(db.Integer, db.ForeignKey('constituency.id'), nullable=False)
    constituency_name = db.Column(db.String(100))  # Add this line
    vote_timestamp = db.Column(db.DateTime, nullable=True)
    blockchain_vote_hash = db.Column(db.String(200), nullable=True)

# ========== SECURITY FUNCTIONS ==========
# Email Alert System
def send_alert_email(subject, body):
    sender_email = "s979653@gmail.com"
    receiver_email = "s979653@gmail.com"
    password = "vywk lvlg daay jbci"  # In production, use environment variables
    
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        app.logger.info("Alert email sent!")
    except Exception as e:
        app.logger.error(f"Error sending email alert: {e}")

# XSS Detection
def detect_xss(query):
    xss_patterns = [r"<script.*?>.*?</script>", r"on\w+=['\"].*?['\"]", r"javascript:"]
    for pattern in xss_patterns:
        if re.search(pattern, str(query), re.IGNORECASE):
            ip = request.remote_addr
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            app.logger.warning(f"🚨 XSS Attempt | IP: {ip} | Query: {query}")
            subject = "🚨 XSS Attempt Detected"
            body = f"🚨 Suspicious Activity Detected\n\nTime: {timestamp}\nIP Address: {ip}\nQuery: {query}"
            send_alert_email(subject, body)
            return True
    return False

# SQL Injection Detection
def detect_sqli(input_string):
    sqli_pattern = r"(?:')|(?:--)|(/\*)|(\*/)|(%27)|(%23)|(%3D)|(;)|(\b(OR|AND)\b)"
    if re.search(sqli_pattern, str(input_string), re.IGNORECASE):
        ip = request.remote_addr
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        app.logger.warning(f"🚨 SQL Injection Attempt | IP: {ip} | Query: {input_string}")
        subject = "🚨 SQL Injection Attempt Detected"
        body = f"🚨 Suspicious Activity Detected\n\nTime: {timestamp}\nIP Address: {ip}\nQuery: {input_string}"
        send_alert_email(subject, body)
        return True
    return False

# Login attempt tracking
login_attempts = defaultdict(list)

# ========== ROUTES ==========
@app.route('/')
def index():
    return redirect(url_for('admin_dashboard') if 'admin_id' in session else url_for('admin_login'))

# Admin routes
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    # Track login attempts for spam detection
    ip = request.remote_addr
    current_time = time()
    
    # Cleanup old timestamps (only keep attempts from last 60 seconds)
    login_attempts[ip] = [t for t in login_attempts[ip] if current_time - t < 60]
    login_attempts[ip].append(current_time)
    
    # Check for login spam
    if len(login_attempts[ip]) > 5:
        app.logger.warning(f"🚨 Login spam detected from {ip}")
        send_alert_email(
            "🚨 Login Spam Detected",
            f"IP {ip} made {len(login_attempts[ip])} login attempts within 60 seconds."
        )
        flash("Too many login attempts. Please try again later.", "danger")
        return render_template('admin_login.html')
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Security checks
        if detect_xss(username) or detect_xss(password):
            flash("Suspicious input detected", "danger")
            return redirect(url_for('admin_login'))
        
        if detect_sqli(username) or detect_sqli(password):
            flash("Suspicious input detected", "danger")
            return redirect(url_for('admin_login'))
        
        admin = Admin.query.filter_by(username=username, password=password).first()
        if admin:
            session['admin_id'] = admin.id
            app.logger.info(f"Admin login successful: {username} from {ip}")
            return redirect(url_for('admin_dashboard'))
        else:
            app.logger.warning(f"Failed admin login attempt: {username} from {ip}")
            flash('Invalid username or password', 'danger')
    
    return render_template('admin_login.html',current_year=datetime.now().year)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_id', None)
    session.pop('current_voter_id', None)
    return redirect(url_for('admin_login'))


@app.route('/vote/success')
def vote_success():
    """
    Display a success page after a vote has been cast
    This page will automatically redirect to the admin dashboard after 3 seconds
    """
    return render_template('vote_success.html', admin_url=url_for('admin_dashboard'))


@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    
    return render_template('admin_dashboard.html')

@app.route('/commission-board')
def commission_board():
    constituencies = Constituency.query.all()
    candidates = Candidate.query.all()
    total_voters = Voter.query.count()
    total_votes_cast = Voter.query.filter_by(voted=True).count()
    return render_template('commission_board.html',constituencies=constituencies,
                          candidates=candidates,
                          total_voters=total_voters,
                          total_votes_cast=total_votes_cast)

@app.route('/login-vote')
def login_vote():
    return render_template('login-vote.html')

@app.route('/admin/verify-voter', methods=['POST'])
def verify_voter():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    
    voter_id = request.form['voter_id']
    
    # Security checks
    if detect_xss(voter_id) or detect_sqli(voter_id):
        flash("Suspicious input detected", "danger")
        return redirect(url_for('admin_dashboard'))
    
    voter = Voter.query.filter_by(voter_id=voter_id).first()
    
    if not voter:
        flash('Voter ID not found', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    if voter.voted:
        flash('This voter has already cast their vote', 'warning')
        return redirect(url_for('admin_dashboard'))
    
    # Store voter_id in session for the voting screen
    session['current_voter_id'] = voter_id
    app.logger.info(f"Voter verified: {voter_id}")
    
    return redirect(url_for('voting_screen'))

# Search route with security
@app.route('/search')
def search():
    query = request.args.get('query', '')

    # XSS Detection
    if detect_xss(query):
        flash("⚠️ XSS Detected!", "danger")
        return redirect(url_for('index'))

    # SQL Injection Detection
    if detect_sqli(query):
        flash("🚨 SQL Injection Detected!", "danger")
        return redirect(url_for('index'))

    return render_template('search_results.html', query=query)

# Voter routes
@app.route('/voting-screen')
def voting_screen():
    if 'current_voter_id' not in session:
        return redirect(url_for('admin_dashboard'))
    
    voter_id = session['current_voter_id']
    voter = Voter.query.filter_by(voter_id=voter_id).first()
    
    if not voter:
        flash('Voter ID not found', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    if voter.voted:
        flash('This voter has already cast their vote', 'warning')
        session.pop('current_voter_id', None)
        return redirect(url_for('admin_dashboard'))
    
    candidates = Candidate.query.filter_by(constituency_id=voter.constituency_id).all()
    
    return render_template('voting_screen.html', candidates=candidates, voter=voter)

@app.route('/cast-vote', methods=['POST'])
def cast_vote():
    if 'current_voter_id' not in session:
        return redirect(url_for('admin_dashboard'))
    
    try:
        voter_id = session['current_voter_id']
        candidate_id = int(request.form['candidate_id'])
        
        voter = Voter.query.filter_by(voter_id=voter_id).first()
        candidate = Candidate.query.get(candidate_id)
        
        if not voter or not candidate:
            flash('Invalid voting attempt', 'danger')
            return redirect(url_for('admin_dashboard'))
        
        if voter.voted:
            flash('This voter has already cast their vote', 'warning')
            session.pop('current_voter_id', None)
            return redirect(url_for('admin_dashboard'))
        
        # Add vote to blockchain
        vote_data = voting_blockchain.add_vote(voter_id, candidate_id, voter.constituency_id)
        
        # Mine the block
        new_block = voting_blockchain.mine_pending_votes()
        
        # Save blockchain to file
        voting_blockchain.save_to_file()
        
        # Update candidate votes count in database
        candidate.votes += 1
        
        # Mark voter as voted
        voter.voted = True
        voter.vote_timestamp = datetime.now()
        voter.blockchain_vote_hash = new_block.hash if new_block else "pending"
        
        db.session.commit()
        
        app.logger.info(f"Vote cast successfully: Voter {voter_id} for Candidate {candidate_id}")
        flash('Vote cast successfully and recorded on blockchain', 'success')
        session.pop('current_voter_id', None)
        
        return redirect(url_for('vote_success'))
    except Exception as e:
        app.logger.error(f"Error casting vote: {e}")
        flash('An error occurred while casting your vote', 'danger')
        return redirect(url_for('admin_dashboard'))


# Admin statistics and reports
@app.route('/admin/statistics')
def admin_statistics():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    
    constituencies = Constituency.query.all()
    candidates = Candidate.query.all()
    total_voters = Voter.query.count()
    total_votes_cast = Voter.query.filter_by(voted=True).count()
    
    # Get blockchain status
    blockchain_valid = voting_blockchain.is_chain_valid()
    blockchain_blocks = len(voting_blockchain.chain)
    
    return render_template('admin_statistics.html', 
                          constituencies=constituencies,
                          candidates=candidates,
                          total_voters=total_voters,
                          total_votes_cast=total_votes_cast,
                          blockchain_valid=blockchain_valid,
                          blockchain_blocks=blockchain_blocks)

@app.route('/admin/blockchain-status')
def blockchain_status():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    
    chain_data = []
    for block in voting_blockchain.chain:
        block_data = {
            'index': block.index,
            'timestamp': datetime.fromtimestamp(block.timestamp).strftime('%Y-%m-%d %H:%M:%S'),
            'votes_count': len(block.votes),
            'hash': block.hash,
            'previous_hash': block.previous_hash,
        }
        chain_data.append(block_data)
    
    blockchain_valid = voting_blockchain.is_chain_valid()
    pending_votes = len(voting_blockchain.pending_votes)
    
    return render_template('blockchain_status.html', 
                          blockchain=chain_data, 
                          is_valid=blockchain_valid,
                          pending_votes=pending_votes)
@app.route('/admin/blockchain-decryption')
def blockchain_decryption():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    
    # Get all votes from the blockchain
    blockchain_votes = voting_blockchain.get_all_votes()
    
    # Prepare vote details with more information
    decrypted_votes = []
    for vote in blockchain_votes:
        # Find the corresponding voter and candidate details
        voter = Voter.query.filter_by(voter_id=vote['voter_id']).first()
        candidate = Candidate.query.get(vote['candidate_id'])
        constituency = Constituency.query.get(candidate.constituency_id) if candidate else None
        
        decrypted_vote = {
            'original_voter_id': vote['voter_id'],
            'candidate_name': candidate.name if candidate else 'Unknown',
            'candidate_party': candidate.party if candidate else 'Unknown',
            'constituency_name': constituency.name if constituency else 'Unknown',
            'timestamp': datetime.fromtimestamp(vote['timestamp']).strftime('%Y-%m-%d %H:%M:%S')
        }
        decrypted_votes.append(decrypted_vote)
    
    return render_template('blockchain_decryption.html', 
                           decrypted_votes=decrypted_votes,
                           total_votes=len(decrypted_votes))
@app.route('/api/blockchain/verify')
def verify_blockchain():
    is_valid = voting_blockchain.is_chain_valid()
    return jsonify({
        'valid': is_valid,
        'blocks': len(voting_blockchain.chain),
        'pending_votes': len(voting_blockchain.pending_votes)
    })

# Add security headers to all responses
@app.after_request
def add_security_headers(response):
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' https://cdn.jsdelivr.net; style-src 'self' https://cdn.jsdelivr.net; img-src 'self';"
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response

# Make sure templates directory exists
@app.before_request
def check_setup():
    # Ensure templates directory exists
    if not os.path.exists(os.path.join(app.root_path, 'templates')):
        os.makedirs(os.path.join(app.root_path, 'templates'))
    
    # Ensure static directory exists 
    static_dir = os.path.join(app.root_path, 'static')
    if not os.path.exists(static_dir):
        os.makedirs(static_dir)
        
    # Ensure CSS folder exists in static
    css_dir = os.path.join(static_dir, 'css')
    if not os.path.exists(css_dir):
        os.makedirs(css_dir)
        
        # Create a basic style.css file
        with open(os.path.join(css_dir, 'style.css'), 'w') as f:
            f.write("""
/* Custom styling for the voting system */
body {
    padding-top: 80px;
    background-color: #f8f9fa;
}

.admin-screen, .voter-screen {
    margin-top: 20px;
}

.candidate-card {
    transition: transform 0.2s;
    cursor: pointer;
}

.candidate-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 4px 8px rgba(0,0,0,0.1);
}

.card {
    margin-bottom: 20px;
}
""")
    
    # Ensure JS folder exists in static
    js_dir = os.path.join(static_dir, 'js')
    if not os.path.exists(js_dir):
        os.makedirs(js_dir)
        
        # Create a basic scripts.js file
        with open(os.path.join(js_dir, 'scripts.js'), 'w') as f:
            f.write("""
// JavaScript for the voting application
document.addEventListener('DOMContentLoaded', function() {
    // Automatically close alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const closeButton = alert.querySelector('.btn-close');
            if (closeButton) {
                closeButton.click();
            }
        }, 5000);
    });
    
    // Verify blockchain integrity when button is clicked
    const verifyButton = document.getElementById('verify-blockchain');
    if (verifyButton) {
        verifyButton.addEventListener('click', function() {
            fetch('/api/blockchain/verify')
                .then(response => response.json())
                .then(data => {
                    const statusElement = document.getElementById('blockchain-status');
                    document.getElementById('blocks-count').textContent = data.blocks;
                    document.getElementById('pending-votes').textContent = data.pending_votes;
                    
                    if (data.valid) {
                        statusElement.className = 'badge bg-success';
                        statusElement.textContent = 'Valid ✓';
                    } else {
                        statusElement.className = 'badge bg-danger';
                        statusElement.textContent = 'Invalid ❌';
                    }
                })
                .catch(err => console.error('Error verifying blockchain:', err));
        });
    }
});
""")


# Initialize database
@app.cli.command('init-db')
def init_db_command():
    db.create_all()
    
    # Add default admin if not exists
    if not Admin.query.filter_by(username='admin').first():
        admin = Admin(username='admin', password='admin123')
        db.session.add(admin)
    
    # Create sample constituencies if none exist
    if Constituency.query.count() == 0:
        constituencies = [
            Constituency(name="North District"),
            Constituency(name="South District"),
            Constituency(name="East District"),
        ]
        db.session.add_all(constituencies)
    
    db.session.commit()
    print('Database initialized successfully.')

# Create a command to add sample data
@app.cli.command('add-sample-data')
def add_sample_data():
    # Create sample constituencies if none exist
    if Constituency.query.count() == 0:
        constituencies = [
            Constituency(name="North District"),
            Constituency(name="South District"),
            Constituency(name="East District"),
        ]
        db.session.add_all(constituencies)
        db.session.commit()
    
    # Add candidates
    north = Constituency.query.filter_by(name="North District").first()
    south = Constituency.query.filter_by(name="South District").first()
    east = Constituency.query.filter_by(name="East District").first()
    
    candidates = [
        Candidate(name="John Smith", party="Progressive Party", constituency_id=north.id),
        Candidate(name="Sarah Johnson", party="Conservative Party", constituency_id=north.id),
        Candidate(name="Michael Brown", party="Liberty Party", constituency_id=north.id),
        Candidate(name="Emily Wilson", party="Progressive Party", constituency_id=south.id),
        Candidate(name="David Lee", party="Conservative Party", constituency_id=south.id),
        Candidate(name="Jessica Chen", party="Liberty Party", constituency_id=east.id),
        Candidate(name="Robert Taylor", party="Progressive Party", constituency_id=east.id),
    ]
    db.session.add_all(candidates)
    
    # Add voters
    import random
    import string
    
    def generate_voter_id():
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    
    voters = []
    constituencies = [north, south, east]
    names = ["Alice", "Bob", "Charlie", "Diana", "Edward", "Fiona", "George", "Hannah",
             "Ian", "Julia", "Kevin", "Laura", "Mark", "Natalie", "Oliver", "Patricia",
             "Quinn", "Rachel", "Steven", "Tina", "Ulysses", "Victoria", "Walter", "Xena",
             "Yasmin", "Zachary"]
    
    for name in names:
        constituency = random.choice(constituencies)
        voters.append(Voter(
            name=f"{name} {random.choice(['Smith', 'Johnson', 'Williams', 'Brown', 'Jones'])}",
            voter_id=generate_voter_id(),
            constituency_id=constituency.id
            
        ))
    
    db.session.add_all(voters)
    db.session.commit()
    
    print(f"Added {len(candidates)} candidates and {len(voters)} voters to the database.")

if __name__ == '__main__':
    app.run(debug=True)