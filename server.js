const express = require('express');
const multer = require('multer');
const fs = require('fs');
const path = require('path');
const cors = require('cors');

const app = express();
const port = 3000;

// Middleware
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(cors());
app.use(express.static('public'));
app.use('/uploads', express.static('uploads'));
app.use('/models', express.static('models')); // Serve the face-api.js models

// Set up storage for uploaded images
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, 'uploads/');
  },
  filename: (req, file, cb) => {
    cb(null, Date.now() + path.extname(file.originalname));
  }
});

const upload = multer({ storage: storage });

// Ensure directories exist
const ensureDirExists = (dirPath) => {
  if (!fs.existsSync(dirPath)) {
    fs.mkdirSync(dirPath, { recursive: true });
    console.log(`Created directory: ${dirPath}`);
  }
};

ensureDirExists('uploads');
ensureDirExists('public');
ensureDirExists('models');

// Data files
const usersFilePath = path.join(__dirname, 'users.json');
const adminsFilePath = path.join(__dirname, 'admin.json');
const electionOfficialsFilePath = path.join(__dirname, 'electioncommision.json');

// Function to read users from file
const readUsers = () => {
  try {
    if (fs.existsSync(usersFilePath)) {
      const data = fs.readFileSync(usersFilePath, 'utf8');
      return JSON.parse(data);
    }
    return [];
  } catch (error) {
    console.error('Error reading users file:', error);
    return [];
  }
};

// Function to read admins from file
const readAdmins = () => {
  try {
    if (fs.existsSync(adminsFilePath)) {
      const data = fs.readFileSync(adminsFilePath, 'utf8');
      return JSON.parse(data);
    }
    return [];
  } catch (error) {
    console.error('Error reading admin file:', error);
    return [];
  }
};

// Function to read election officials from file
const readElectionOfficials = () => {
  try {
    if (fs.existsSync(electionOfficialsFilePath)) {
      const data = fs.readFileSync(electionOfficialsFilePath, 'utf8');
      return JSON.parse(data);
    }
    return [];
  } catch (error) {
    console.error('Error reading election officials file:', error);
    return [];
  }
};

// Function to write users to file
const writeUsers = (users) => {
  try {
    // Make sure we're writing to the correct file path
    console.log(`Writing to users file at: ${usersFilePath}`);
    fs.writeFileSync(usersFilePath, JSON.stringify(users, null, 2), 'utf8');
    console.log(`Users file updated. Current users count: ${users.length}`);
    return true;
  } catch (error) {
    console.error('Error writing users file:', error);
    console.error('Error details:', error.message);
    console.error('Error stack:', error.stack);
    return false;
  }
};

// Function to write election officials to file
const writeElectionOfficials = (officials) => {
  try {
    console.log(`Writing to election officials file at: ${electionOfficialsFilePath}`);
    fs.writeFileSync(electionOfficialsFilePath, JSON.stringify(officials, null, 2), 'utf8');
    console.log(`Election officials file updated. Current officials count: ${officials.length}`);
    return true;
  } catch (error) {
    console.error('Error writing election officials file:', error);
    console.error('Error details:', error.message);
    console.error('Error stack:', error.stack);
    return false;
  }
};

// Register a new face
app.post('/register', upload.single('image'), (req, res) => {
  try {
    const { username, descriptor } = req.body;
    
    if (!username || !descriptor) {
      return res.status(400).json({ success: false, message: 'Username and face descriptor are required' });
    }
    
    // Parse the face descriptor
    const faceDescriptor = JSON.parse(descriptor);
    
    // Read existing users
    const users = readUsers();
    
    // Check if username already exists
    const existingUser = users.find(user => user.username === username);
    if (existingUser) {
      return res.status(400).json({ success: false, message: 'Username already exists' });
    }
    
    // Add new user
    const newUser = {
      id: Date.now().toString(),
      username,
      faceDescriptor,
      imagePath: req.file ? req.file.path : null,
      registeredAt: new Date().toISOString()
    };
    
    users.push(newUser);
    
    // Save users to file
    writeUsers(users);
    
    res.json({ 
      success: true, 
      message: 'Face registered successfully', 
      user: {
        id: newUser.id,
        username: newUser.username,
        imagePath: newUser.imagePath
      }
    });
  } catch (error) {
    console.error('Registration error:', error);
    res.status(500).json({ success: false, message: 'Registration failed', error: error.message });
  }
});

// Register a new election official
app.post('/register-election-official', upload.single('image'), (req, res) => {
  try {
    const { username, role, descriptor } = req.body;
    
    if (!username || !role || !descriptor) {
      return res.status(400).json({ success: false, message: 'Username, role, and face descriptor are required' });
    }
    
    // Parse the face descriptor
    const faceDescriptor = JSON.parse(descriptor);
    
    // Read existing officials
    const officials = readElectionOfficials();
    
    // Check if username already exists
    const existingOfficial = officials.find(official => official.username === username);
    if (existingOfficial) {
      return res.status(400).json({ success: false, message: 'Official username already exists' });
    }
    
    // Add new official
    const newOfficial = {
      id: Date.now().toString(),
      username,
      role,
      faceDescriptor,
      imagePath: req.file ? req.file.path : null,
      registeredAt: new Date().toISOString()
    };
    
    officials.push(newOfficial);
    
    // Save officials to file
    writeElectionOfficials(officials);
    
    res.json({ 
      success: true, 
      message: 'Election official registered successfully', 
      official: {
        id: newOfficial.id,
        username: newOfficial.username,
        role: newOfficial.role,
        imagePath: newOfficial.imagePath
      }
    });
  } catch (error) {
    console.error('Election official registration error:', error);
    res.status(500).json({ success: false, message: 'Registration failed', error: error.message });
  }
});

// Login with face
app.post('/login', (req, res) => {
  try {
    const { matchResult, isAdmin } = req.body;
    
    if (!matchResult || matchResult.match === undefined) {
      return res.status(400).json({ success: false, message: 'Match result is required' });
    }
    
    if (matchResult.match) {
      res.json({ 
        success: true, 
        message: 'Authentication successful', 
        user: {
          username: matchResult.user.username,
          confidence: matchResult.distance,
          isAdmin: isAdmin || false
        }
      });
    } else {
      res.json({ success: false, message: 'Authentication failed', reason: 'No matching face found' });
    }
  } catch (error) {
    console.error('Login error:', error);
    res.status(500).json({ success: false, message: 'Login failed', error: error.message });
  }
});

// Election commission official login
app.post('/election-login', (req, res) => {
  try {
    const { matchResult } = req.body;
    
    if (!matchResult || matchResult.match === undefined) {
      return res.status(400).json({ success: false, message: 'Match result is required' });
    }
    
    if (matchResult.match) {
      res.json({ 
        success: true, 
        message: 'Election official authentication successful', 
        user: {
          username: matchResult.user.username,
          role: matchResult.user.role,
          confidence: matchResult.distance
        }
      });
    } else {
      res.json({ success: false, message: 'Authentication failed', reason: 'No matching face found or insufficient confidence' });
    }
  } catch (error) {
    console.error('Election login error:', error);
    res.status(500).json({ success: false, message: 'Election official login failed', error: error.message });
  }
});

// Get all users (for client-side face matching)
app.get('/users', (req, res) => {
  try {
    const users = readUsers();
    res.json(users);
  } catch (error) {
    console.error('Error retrieving users:', error);
    res.status(500).json({ success: false, message: 'Failed to retrieve users', error: error.message });
  }
});

// Get all admins (for client-side face matching)
app.get('/admins', (req, res) => {
  try {
    const admins = readAdmins();
    res.json(admins);
  } catch (error) {
    console.error('Error retrieving admins:', error);
    res.status(500).json({ success: false, message: 'Failed to retrieve admins', error: error.message });
  }
});

// Get all election officials (for client-side face matching)
app.get('/election-officials', (req, res) => {
  try {
    const officials = readElectionOfficials();
    res.json(officials);
  } catch (error) {
    console.error('Error retrieving election officials:', error);
    res.status(500).json({ success: false, message: 'Failed to retrieve election officials', error: error.message });
  }
});

// Authenticate admin
app.post('/admin-login', (req, res) => {
  try {
    const { matchResult } = req.body;
    
    if (!matchResult || matchResult.match === undefined) {
      return res.status(400).json({ success: false, message: 'Match result is required' });
    }
    
    if (matchResult.match) {
      res.json({ 
        success: true, 
        message: 'Admin authentication successful', 
        admin: {
          username: matchResult.user.username,
          confidence: matchResult.distance
        }
      });
    } else {
      res.json({ success: false, message: 'Admin authentication failed', reason: 'No matching face found' });
    }
  } catch (error) {
    console.error('Admin login error:', error);
    res.status(500).json({ success: false, message: 'Admin login failed', error: error.message });
  }
});

// Delete user endpoint
app.post('/delete-user', (req, res) => {
    try {
        console.log('Delete user request received:', req.body);
        const { username } = req.body;
        
        if (!username) {
            console.log('Delete user failed: No username provided');
            return res.status(400).json({ success: false, message: 'Username is required' });
        }
        if (username === "admin") {
          console.log('Delete user failed: Cannot delete admin');
          return res.status(400).json({ success: false, message: 'Cannot delete the admin user' });
        }
        // Read current users
        const users = readUsers();
        console.log(`Current users count: ${users.length}`);
        console.log(`Looking to delete user: ${username}`);
        
        // Find user to verify they exist
        const userExists = users.some(user => user.username === username);
        if (!userExists) {
            console.log(`User not found: ${username}`);
            return res.status(404).json({ success: false, message: 'User not found' });
        }
        
        // Filter out the user to delete
        const updatedUsers = users.filter(user => user.username !== username);
        console.log(`Users after filter: ${updatedUsers.length}`);
        
        // Write the updated users back to file
        const writeSuccess = writeUsers(updatedUsers);
        
        if (writeSuccess) {
            console.log(`User ${username} deleted successfully`);
            return res.json({ success: true, message: 'User deleted successfully' });
        } else {
            console.log(`Failed to write updated users after deleting ${username}`);
            return res.status(500).json({ success: false, message: 'Failed to update users file' });
        }
    } catch (error) {
        console.error('Error in delete-user endpoint:', error);
        res.status(500).json({ 
            success: false, 
            message: 'Error deleting user', 
            error: error.message,
            stack: error.stack
        });
    }
});

// Delete election official endpoint
app.post('/delete-election-official', (req, res) => {
    try {
        console.log('Delete election official request received:', req.body);
        const { username } = req.body;
        
        if (!username) {
            console.log('Delete election official failed: No username provided');
            return res.status(400).json({ success: false, message: 'Username is required' });
        }
        
        // Read current officials
        const officials = readElectionOfficials();
        console.log(`Current officials count: ${officials.length}`);
        console.log(`Looking to delete official: ${username}`);
        
        // Find official to verify they exist
        const officialExists = officials.some(official => official.username === username);
        if (!officialExists) {
            console.log(`Election official not found: ${username}`);
            return res.status(404).json({ success: false, message: 'Election official not found' });
        }
        
        // Filter out the official to delete
        const updatedOfficials = officials.filter(official => official.username !== username);
        console.log(`Officials after filter: ${updatedOfficials.length}`);
        
        // Write the updated officials back to file
        const writeSuccess = writeElectionOfficials(updatedOfficials);
        
        if (writeSuccess) {
            console.log(`Election official ${username} deleted successfully`);
            return res.json({ success: true, message: 'Election official deleted successfully' });
        } else {
            console.log(`Failed to write updated officials after deleting ${username}`);
            return res.status(500).json({ success: false, message: 'Failed to update election officials file' });
        }
    } catch (error) {
        console.error('Error in delete-election-official endpoint:', error);
        res.status(500).json({ 
            success: false, 
            message: 'Error deleting election official', 
            error: error.message,
            stack: error.stack
        });
    }
});

// Serve static pages
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

app.get('/voter_login', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'login-vote.html'));
});

app.get('/admin', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'admin.html'));
});

app.get('/election_commission_login', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'election_commission_login.html'));
});

// Redirect to election dashboard after successful login
app.get('/election-dashboard', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'election_dashboard.html'));
});

// Start the server
app.listen(port, () => {
  console.log(`Server running at http://localhost:${port}`);
  console.log(`Make sure you have the face-api.js models in the 'models' directory!`);
  console.log(`Users file location: ${usersFilePath}`);
  console.log(`Admin file location: ${adminsFilePath}`);
  console.log(`Election officials file location: ${electionOfficialsFilePath}`);
  
  // Create election officials file if it doesn't exist
  if (!fs.existsSync(electionOfficialsFilePath)) {
    fs.writeFileSync(electionOfficialsFilePath, JSON.stringify([], null, 2), 'utf8');
    console.log(`Created empty election officials file at: ${electionOfficialsFilePath}`);
  }
});