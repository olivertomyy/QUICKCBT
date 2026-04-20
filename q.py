
import streamlit as st
import random
import json
import os
import tempfile
import io
import pickle
import time

# --- Multi-user Setup ---
SESSIONS_DIR = "user_sessions"
os.makedirs(SESSIONS_DIR, exist_ok=True)

def get_current_username():
    """Get a sanitized version of the current username"""
    username = st.session_state.get('username', 'guest')
    safe_username = "".join([c for c in username if c.isalnum() or c in ('-', '_')]).strip()
    return safe_username if safe_username else "guest"

def get_session_file():
    """Get the persistent session file for the current user"""
    return os.path.join(SESSIONS_DIR, f"{get_current_username()}_session.pkl")

def get_user_questions_file():
    """Get the custom uploaded questions file for the current user"""
    return os.path.join(SESSIONS_DIR, f"{get_current_username()}_questions.json")

def save_session_state():
    """Save critical session state to the user's specific file for persistence"""
    try:
        session_data = {
            'questions': st.session_state.get('questions', []),
            'current_question': st.session_state.get('current_question', 0),
            'score': st.session_state.get('score', 0),
            'answered': st.session_state.get('answered', False),
            'user_answers': st.session_state.get('user_answers', []),
            'exam_completed': st.session_state.get('exam_completed', False),
            'topics': st.session_state.get('topics', {}),
            'questions_loaded': st.session_state.get('questions_loaded', False),
            'last_uploaded_file_name': st.session_state.get('last_uploaded_file_name', None),
            'session_timestamp': time.time()
        }
        with open(get_session_file(), 'wb') as f:
            pickle.dump(session_data, f)
    except Exception as e:
        print(f"Warning: Could not save session: {e}")

def load_session_state():
    """Load user's session state from file if it exists and is recent"""
    try:
        session_file = get_session_file()
        if os.path.exists(session_file):
            file_age = time.time() - os.path.getmtime(session_file)
            if file_age < 24 * 3600:  # 24 hours
                with open(session_file, 'rb') as f:
                    session_data = pickle.load(f)
                return session_data
    except Exception as e:
        print(f"Warning: Could not load session: {e}")
    return None

def load_questions_from_json():
    """Load questions from the user's JSON file or fallback"""
    try:
        user_file = get_user_questions_file()
        if os.path.exists(user_file):
            with open(user_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                questions = extract_questions_from_data(data)
                if questions:
                    st.success(f"✅ Loaded {len(questions)} exam questions from your saved file")
                    return questions
        
        if os.path.exists("programming_questions.json"):
            with open("programming_questions.json", 'r', encoding='utf-8') as f:
                data = json.load(f)
                questions = extract_questions_from_data(data)
                if questions:
                    st.success(f"✅ Loaded {len(questions)} exam questions from shared local file")
                    return questions
        
        st.info("📝 Using built-in exam questions")
        return get_fallback_exam_questions()
        
    except Exception as e:
        st.error(f"❌ Error loading questions: {e}")
        return get_fallback_exam_questions()

# --- FIX: ROBUST QUESTION EXTRACTION ---
def extract_valid_questions(data_list):
    """Filters a list to return ONLY perfectly formatted questions"""
    valid_qs = []
    for q in data_list:
        if isinstance(q, dict) and 'question' in q and 'options' in q and 'correct_answer' in q:
            valid_qs.append(q)
    return valid_qs

def extract_questions_from_data(data):
    """Extract and validate questions from JSON data structure"""
    if isinstance(data, list):
        valid = extract_valid_questions(data)
        if valid: return valid
    
    possible_keys = [
        "programming_languages_exam_questions", "chemistry_questions",
        "questions", "quiz_questions", "exam_questions", "question_bank", "items"
    ]
    
    if isinstance(data, dict):
        for key in possible_keys:
            if key in data and isinstance(data[key], list):
                valid = extract_valid_questions(data[key])
                if valid: return valid
        
        # Fallback loop
        for key, value in data.items():
            if isinstance(value, list):
                valid = extract_valid_questions(value)
                if valid: return valid
                
    return None
# ---------------------------------------

def get_fallback_exam_questions():
    """Provide comprehensive fallback exam questions"""
    # FIX: Removed the outer dict `{"questions": [...]}` wrapper so it is just a flat list `[{...}]`
    return [
    {
      "id": 1,
      "topic": "Definitions and Basic Concepts",
      "question": "What is the correct definition of a Computer Network?",
      "options": {
        "A": "A single computer connected to the internet",
        "B": "A telecommunications network that enables sharing of resources by nodes connected to it",
        "C": "A collection of software programs that share data",
        "D": "A hardware device that stores and processes data"
      },
      "correct_answer": "B",
      "explanation": "A Computer Network is defined as a telecommunications network which enables sharing of resources by the nodes connected to it. Nodes exchange data through connections formed on either cable or wireless media."
    },
    {
      "id": 2,
      "topic": "Definitions and Basic Concepts",
      "question": "Which of the following best describes a 'Node' in a computer network?",
      "options": {
        "A": "A software application running on a server",
        "B": "The physical cable connecting two computers",
        "C": "A device connected to a network capable of receiving, producing, storing, or sending data",
        "D": "The central server that manages all network traffic"
      },
      "correct_answer": "C",
      "explanation": "A Node is defined as any device connected to a network that is capable of receiving, producing, storing, or sending data. This includes computers, servers, printers, routers, and switches."
    },
    {
      "id": 3,
      "topic": "Definitions and Basic Concepts",
      "question": "What is a Protocol in the context of computer networking?",
      "options": {
        "A": "A physical cable used to connect devices",
        "B": "A set of standardized rules for transmission of data from one node to another",
        "C": "The maximum speed of data transfer",
        "D": "The physical arrangement of devices in a network"
      },
      "correct_answer": "B",
      "explanation": "A Protocol is a set of rules standardized for transmission of data from one node to another in a particular network. Examples include HTTP (web), SMTP (email), and IP (routing)."
    },
    {
      "id": 4,
      "topic": "Definitions and Basic Concepts",
      "question": "How is Bandwidth defined in networking?",
      "options": {
        "A": "The physical width of a cable",
        "B": "The number of devices connected to a network",
        "C": "The maximum rate of data transfer through a particular path expressed in bits per second",
        "D": "The distance a signal can travel without degradation"
      },
      "correct_answer": "C",
      "explanation": "Bandwidth is the maximum rate of data transfer through a particular path, expressed in bits per second (bps). It indicates the capacity of a network connection."
    },
    {
      "id": 5,
      "topic": "Definitions and Basic Concepts",
      "question": "What is the difference between physical topology and logical topology?",
      "options": {
        "A": "Physical topology deals with software, logical topology deals with hardware",
        "B": "Physical topology shows cable and device arrangement; logical topology describes how data moves through the network",
        "C": "Physical topology is theoretical; logical topology is practical",
        "D": "They are the same thing described differently"
      },
      "correct_answer": "B",
      "explanation": "Physical topology shows how cables and devices are arranged physically in a network, while logical topology describes how data moves through a network regardless of its physical topology."
    },
    {
      "id": 6,
      "topic": "Micro-Computer Networks",
      "question": "What historical paradigm shift led to the development of Micro-Computer Networks?",
      "options": {
        "A": "The invention of the internet",
        "B": "The shift from distributed computing to centralized mainframe computing",
        "C": "The shift from centralized mainframe computing to distributed computing",
        "D": "The development of wireless technology"
      },
      "correct_answer": "C",
      "explanation": "The term 'Micro-Computer Network' emerged when the paradigm of distributed computing was replacing the earlier dominant centralized computing based on mainframe systems. PCs/laptops replaced mainframes as network nodes."
    },
    {
      "id": 7,
      "topic": "Micro-Computer Networks",
      "question": "In a Peer-to-Peer (P2P) micro-computer network, how do machines function?",
      "options": {
        "A": "Each machine only acts as a client",
        "B": "Each machine only acts as a server",
        "C": "Each machine acts as both server and client simultaneously",
        "D": "One machine is the master and others are slaves"
      },
      "correct_answer": "C",
      "explanation": "In a P2P micro-computer network, each machine serves at once as both server and client, meaning it can both send and request information from other nodes."
    },
    {
      "id": 8,
      "topic": "Network Classification",
      "question": "What is the typical geographic range of a Personal Area Network (PAN)?",
      "options": {
        "A": "Within a single building",
        "B": "Within a city",
        "C": "Around a single person within approximately 10 meters",
        "D": "Across a country"
      },
      "correct_answer": "C",
      "explanation": "A PAN (Personal Area Network) is the smallest-scale network, typically consisting of a single person's devices within a distance of about 10 meters, such as a headset connected to a phone."
    },
    {
      "id": 9,
      "topic": "Network Classification",
      "question": "Which network type is described as a 'privately owned network covering an individual building or campus'?",
      "options": {
        "A": "WAN",
        "B": "MAN",
        "C": "LAN",
        "D": "SAN"
      },
      "correct_answer": "C",
      "explanation": "A LAN (Local Area Network) is a privately owned network that covers an individual building or campus. LANs are known for their great data transfer speed and low cost."
    },
    {
      "id": 10,
      "topic": "Network Classification",
      "question": "What distinguishes a MAN from a LAN and a WAN?",
      "options": {
        "A": "MAN uses wireless technology only",
        "B": "MAN covers an entire town or large campus, combining several LANs, used mainly by governments or large industries",
        "C": "MAN is a private network used only by businesses",
        "D": "MAN is a specialized storage network"
      },
      "correct_answer": "B",
      "explanation": "A MAN (Metropolitan Area Network) covers an entire town or large campus. It combines several LANs and is mainly used by governmental agencies or big industries, placing it between LAN and WAN in scale."
    },
    {
      "id": 11,
      "topic": "Network Classification",
      "question": "What is the largest and most famous example of a WAN?",
      "options": {
        "A": "Ethernet",
        "B": "The Internet",
        "C": "Intranet",
        "D": "Extranet"
      },
      "correct_answer": "B",
      "explanation": "The Internet is the largest and most famous WAN (Wide Area Network). WANs have extended geographic scope that may cover entire continents and are used mostly by large companies."
    },
    {
      "id": 12,
      "topic": "Network Classification",
      "question": "What is a SAN (Storage Area Network)?",
      "options": {
        "A": "A wireless network for mobile devices",
        "B": "A specialized network that provides block-level networked access to storage facilities",
        "C": "A network that covers a single building's storage rooms",
        "D": "A secure network used by the military"
      },
      "correct_answer": "B",
      "explanation": "A SAN (Storage Area Network) is a specialized kind of network that operates in the form of block-level networked access to storage facilities. Such networks serve mainly to connect servers to storage devices."
    },
    {
      "id": 13,
      "topic": "Network Classification",
      "question": "What is the key difference between an Intranet and an Extranet?",
      "options": {
        "A": "Intranets use wireless; Extranets use wired connections",
        "B": "Intranets are internal-only; Extranets extend limited access to external members",
        "C": "Intranets are public; Extranets are private",
        "D": "Intranets are faster than Extranets"
      },
      "correct_answer": "B",
      "explanation": "An Intranet is restricted to internal use by members of an organization. An Extranet is an Intranet extended with limited access to external members of the organization, such as partners or suppliers."
    },
    {
      "id": 14,
      "topic": "Network Classification",
      "question": "How does a Client-Server architecture differ from a Peer-to-Peer (P2P) architecture by access classification?",
      "options": {
        "A": "Client-Server is distributed; P2P is centralized",
        "B": "Client-Server is based on centralized management with servers providing services; P2P treats all nodes equally with no servers",
        "C": "Client-Server has no servers; P2P has many servers",
        "D": "There is no difference between them"
      },
      "correct_answer": "B",
      "explanation": "Client-Server architecture is based on centralized system management with servers providing services to clients. P2P is a distributed architecture with no dedicated servers, treating all nodes equally."
    },
    {
      "id": 15,
      "topic": "Modern Specialized Networks",
      "question": "What is a VPN (Virtual Private Network)?",
      "options": {
        "A": "A high-speed physical cable network",
        "B": "A software solution providing remote access to a private network via a secure tunnel over the Internet",
        "C": "A type of satellite network",
        "D": "A network exclusively for government use"
      },
      "correct_answer": "B",
      "explanation": "A VPN (Virtual Private Network) is a software solution that provides remote access to a private network through creation of a 'secure tunnel' over the Internet, allowing secure communication over public infrastructure."
    },
    {
      "id": 16,
      "topic": "Modern Specialized Networks",
      "question": "What is Software-Defined Networking (SDN)?",
      "options": {
        "A": "A network built entirely from software with no physical components",
        "B": "A network where control over resources is performed via a software application called a controller",
        "C": "A network that uses only software-based routers",
        "D": "A network standard for cloud-only environments"
      },
      "correct_answer": "B",
      "explanation": "SDN (Software-Defined Networking) is a network where control over network resources is performed via a software application called a controller, allowing centralized, programmable network management."
    },
    {
      "id": 17,
      "topic": "Network History",
      "question": "Who are credited with independently developing the concept of packet switching in the early 1960s?",
      "options": {
        "A": "Tim Berners-Lee, Vint Cerf, and Bob Kahn",
        "B": "Leonard Kleinrock, Paul Baran, and Donald Davies",
        "C": "Ray Tomlinson, Robert Metcalfe, and Steve Jobs",
        "D": "Bill Gates, Linus Torvalds, and Dennis Ritchie"
      },
      "correct_answer": "B",
      "explanation": "Leonard Kleinrock, Paul Baran, and Donald Davies independently developed the concept of packet switching in the early 1960s. This concept allowed data to be split into many pieces and routed separately, enabling efficient shared communication lines."
    },
    {
      "id": 18,
      "topic": "Network History",
      "question": "What was the significance of packet switching compared to circuit switching?",
      "options": {
        "A": "Packet switching was slower but more secure",
        "B": "Packet switching required an exclusive line while circuit switching allowed sharing",
        "C": "Packet switching allowed splitting data into pieces for separate routing, enabling multiple users to share one line",
        "D": "Packet switching was only used for voice communication"
      },
      "correct_answer": "C",
      "explanation": "Unlike circuit switching (used by telephone companies) which required an exclusive line, packet switching allowed splitting data into many pieces to route them separately, enabling several users to use one communication line effectively."
    },
    {
      "id": 19,
      "topic": "Network History - ARPANET",
      "question": "When and where was the first ARPANET message sent?",
      "options": {
        "A": "January 1, 1983, between MIT and Harvard",
        "B": "October 29, 1969, between UCLA and the Stanford Research Institute",
        "C": "March 12, 1989, between CERN and MIT",
        "D": "November 5, 1971, between IBM and AT&T"
      },
      "correct_answer": "B",
      "explanation": "On October 29, 1969, the first ARPANET message 'LOGIN' was sent between UCLA and the Stanford Research Institute, though the system failed at the third letter. This demonstrated that remote networking was possible."
    },
    {
      "id": 20,
      "topic": "Network History - ARPANET",
      "question": "Who invented Ethernet and in what year?",
      "options": {
        "A": "Vint Cerf in 1983",
        "B": "Ray Tomlinson in 1971",
        "C": "Robert Metcalfe in 1973",
        "D": "Tim Berners-Lee in 1989"
      },
      "correct_answer": "C",
      "explanation": "Robert Metcalfe invented Ethernet in 1973, providing fast connection of computers in the vicinity via cable. This became the foundation for local area networking."
    },
    {
      "id": 21,
      "topic": "Network History - ARPANET",
      "question": "What was the significance of Cyclades network introduced in 1973?",
      "options": {
        "A": "It was the first wireless network",
        "B": "It was the first network to demonstrate the importance of end-to-end communication",
        "C": "It introduced the email protocol",
        "D": "It was the first commercial internet provider"
      },
      "correct_answer": "B",
      "explanation": "Cyclades (1973) was the first network to show the importance of end-to-end communication rather than delivering information through the network itself, a principle that influenced the internet's design."
    },
    {
      "id": 22,
      "topic": "Network History - Internet Birth",
      "question": "What problem did TCP/IP solve in the 1980s?",
      "options": {
        "A": "It solved the problem of slow data transfer speeds",
        "B": "It solved the problem of different networks (ARPANET, PRNET, SATNET) being unable to communicate due to different protocols",
        "C": "It solved the problem of physical cable damage",
        "D": "It solved the problem of computer viruses"
      },
      "correct_answer": "B",
      "explanation": "In the 1980s, different networks existed but couldn't communicate with each other because they used different protocols. Vint Cerf and Bob Kahn solved this with TCP/IP, creating a universal protocol suite."
    },
    {
      "id": 23,
      "topic": "Network History - Internet Birth",
      "question": "What date is considered the official beginning of the modern Internet?",
      "options": {
        "A": "October 29, 1969",
        "B": "March 12, 1989",
        "C": "January 1, 1983",
        "D": "August 6, 1991"
      },
      "correct_answer": "C",
      "explanation": "January 1, 1983 was marked as the official date of switching ARPANET to TCP/IP, which is considered the beginning of today's internet and the day that created a universal language for all networks."
    },
    {
      "id": 24,
      "topic": "Network History",
      "question": "What did the DNS (Domain Name System), introduced in 1984, replace?",
      "options": {
        "A": "Email addresses",
        "B": "Long lists of IP numbers called 'hosts.txt'",
        "C": "Physical postal addresses",
        "D": "MAC addresses"
      },
      "correct_answer": "B",
      "explanation": "DNS was introduced in 1984 as a replacement for long lists of IP numbers called 'hosts.txt', allowing users to remember human-friendly names like example.com rather than numeric addresses."
    },
    {
      "id": 25,
      "topic": "Network History - WWW",
      "question": "Who invented the World Wide Web and where?",
      "options": {
        "A": "Vint Cerf at DARPA in 1983",
        "B": "Tim Berners-Lee at CERN in 1989",
        "C": "Marc Andreessen at NCSA in 1993",
        "D": "Ray Tomlinson at BBN in 1971"
      },
      "correct_answer": "B",
      "explanation": "The World Wide Web was invented by Tim Berners-Lee at CERN in 1989. It opened access to the Internet for ordinary people by providing a user-friendly interface for accessing information."
    },
    {
      "id": 26,
      "topic": "Network History - WWW",
      "question": "What did the release of the Mosaic browser in 1993 accomplish?",
      "options": {
        "A": "It introduced the first email system",
        "B": "It made the Web graphic-based and convenient for general use",
        "C": "It replaced the TCP/IP protocol",
        "D": "It created the first ISP"
      },
      "correct_answer": "B",
      "explanation": "The release of the Mosaic browser in 1993 made the Web graphic-based and convenient for general users, significantly expanding internet adoption beyond academic and technical communities."
    },
    {
      "id": 27,
      "topic": "Network History",
      "question": "In what year was the IEEE 802.11 (Wi-Fi) standard published?",
      "options": {
        "A": "1983",
        "B": "1993",
        "C": "1997",
        "D": "2003"
      },
      "correct_answer": "C",
      "explanation": "The IEEE 802.11 standard (Wi-Fi) was published in 1997, standardizing wireless local area networking and enabling the wireless connectivity that is ubiquitous today."
    },
    {
      "id": 28,
      "topic": "Networking Principles",
      "question": "What is the most vital principle in computer networking architecture?",
      "options": {
        "A": "Centralized control of all network resources",
        "B": "Layered abstraction, which enables creating new technologies for one layer without altering the overall structure",
        "C": "Maximum speed transmission at all times",
        "D": "Physical redundancy of all cables"
      },
      "correct_answer": "B",
      "explanation": "The most vital principle in computer networking is layered abstraction. It enables the creation of new technologies for a particular layer without altering the overall structure, making the system modular and adaptable."
    },
    {
      "id": 29,
      "topic": "OSI Model",
      "question": "How many layers does the OSI Reference Model contain?",
      "options": {
        "A": "4",
        "B": "5",
        "C": "6",
        "D": "7"
      },
      "correct_answer": "D",
      "explanation": "The OSI (Open Systems Interconnection) Reference Model is divided into 7 layers: Physical, Data Link, Network, Transport, Session, Presentation, and Application."
    },
    {
      "id": 30,
      "topic": "OSI Model",
      "question": "Which OSI layer is responsible for bit-stream transport over physical media?",
      "options": {
        "A": "Data Link Layer",
        "B": "Network Layer",
        "C": "Physical Layer",
        "D": "Transport Layer"
      },
      "correct_answer": "C",
      "explanation": "The Physical Layer (Layer 1) deals with bit-stream transport over various physical media such as cables and radio waves. It handles the raw transmission of bits."
    },
    {
      "id": 31,
      "topic": "OSI Model",
      "question": "Which OSI layer facilitates data transmission between nodes with error correction and uses MAC addresses?",
      "options": {
        "A": "Physical Layer",
        "B": "Data Link Layer",
        "C": "Network Layer",
        "D": "Transport Layer"
      },
      "correct_answer": "B",
      "explanation": "The Data Link Layer (Layer 2) facilitates data transmission from one node to another with error correction at the physical level, using protocols like Ethernet and MAC addresses for addressing."
    },
    {
      "id": 32,
      "topic": "OSI Model",
      "question": "Which OSI layer is responsible for packet routing and logical addressing using IP addresses?",
      "options": {
        "A": "Data Link Layer",
        "B": "Transport Layer",
        "C": "Network Layer",
        "D": "Session Layer"
      },
      "correct_answer": "C",
      "explanation": "The Network Layer (Layer 3) is responsible for packet routing and logical addressing using IP addresses. It determines the path data takes across multiple networks."
    },
    {
      "id": 33,
      "topic": "OSI Model",
      "question": "Which OSI layer enables end-to-end communication, flow control, and error recovery using TCP and UDP?",
      "options": {
        "A": "Network Layer",
        "B": "Session Layer",
        "C": "Transport Layer",
        "D": "Presentation Layer"
      },
      "correct_answer": "C",
      "explanation": "The Transport Layer (Layer 4) enables end-to-end communication, flow control, and error recovery. TCP and UDP are key Transport Layer protocols."
    },
    {
      "id": 34,
      "topic": "OSI Model",
      "question": "What is the function of the Presentation Layer in the OSI model?",
      "options": {
        "A": "It manages application sessions",
        "B": "It manages data translation and encryption",
        "C": "It routes packets between networks",
        "D": "It provides the interface for applications"
      },
      "correct_answer": "B",
      "explanation": "The Presentation Layer (Layer 6) manages data translation and encryption. Examples include SSL/TLS for security and JPEG for image formatting."
    },
    {
      "id": 35,
      "topic": "TCP/IP Model",
      "question": "How many layers does the TCP/IP model have?",
      "options": {
        "A": "2",
        "B": "4 or 5",
        "C": "7",
        "D": "10"
      },
      "correct_answer": "B",
      "explanation": "The TCP/IP model has 4 or 5 layers (Network Access, Internet, Transport, and Application), combining several OSI layers. Unlike the OSI model which is conceptual, TCP/IP is the operational system running the Internet."
    },
    {
      "id": 36,
      "topic": "Data Encapsulation",
      "question": "What is the process of 'Encapsulation' in networking?",
      "options": {
        "A": "Encrypting all data before transmission",
        "B": "Compressing data to save bandwidth",
        "C": "As data moves down the layers, each layer adds a header with control information",
        "D": "Converting digital data to analog signals"
      },
      "correct_answer": "C",
      "explanation": "Encapsulation is the process where, as data moves down the OSI/TCP-IP layers, each layer adds a header containing control information such as IP addresses and port numbers, wrapping the data from the layer above."
    },
    {
      "id": 37,
      "topic": "Data Encapsulation",
      "question": "What data unit is created at the Data Link Layer during encapsulation?",
      "options": {
        "A": "Segment",
        "B": "Packet",
        "C": "Frame",
        "D": "Bit"
      },
      "correct_answer": "C",
      "explanation": "At the Data Link Layer, the Network Layer packet is placed into a Frame, which adds a header with MAC addresses and a trailer for error checking."
    },
    {
      "id": 38,
      "topic": "Data Encapsulation",
      "question": "What data unit is created at the Transport Layer during encapsulation?",
      "options": {
        "A": "Bit",
        "B": "Segment",
        "C": "Packet",
        "D": "Frame"
      },
      "correct_answer": "B",
      "explanation": "At the Transport Layer, data is broken into Segments, with a header added containing port numbers (e.g., Port 80 for web traffic)."
    },
    {
      "id": 39,
      "topic": "Networking Principles",
      "question": "What is the key difference between TCP and UDP in terms of connection type?",
      "options": {
        "A": "TCP is connectionless; UDP is connection-oriented",
        "B": "TCP is connection-oriented; UDP is connectionless",
        "C": "Both TCP and UDP are connection-oriented",
        "D": "Both TCP and UDP are connectionless"
      },
      "correct_answer": "B",
      "explanation": "TCP (Transmission Control Protocol) is connection-oriented, using a three-way handshake and ensuring reliable delivery. UDP (User Datagram Protocol) is connectionless and does not guarantee delivery, but is faster."
    },
    {
      "id": 40,
      "topic": "Networking Principles",
      "question": "TCP performs a three-way handshake before sending packets. What is the main benefit of this?",
      "options": {
        "A": "It increases transmission speed",
        "B": "It ensures reliable delivery by verifying both parties are ready before data transfer",
        "C": "It reduces the size of data packets",
        "D": "It encrypts the data before sending"
      },
      "correct_answer": "B",
      "explanation": "TCP's three-way handshake ensures that both sender and receiver are ready and communicating before data is actually transmitted, providing reliable, ordered delivery of packets."
    },
    {
      "id": 41,
      "topic": "Networking Principles",
      "question": "Which protocol is best suited for video streaming and online gaming, and why?",
      "options": {
        "A": "TCP, because it guarantees delivery",
        "B": "UDP, because it is faster and does not require error checking or delivery confirmation",
        "C": "HTTP, because it is a widely used protocol",
        "D": "SMTP, because it handles real-time data"
      },
      "correct_answer": "B",
      "explanation": "UDP is best for streaming and online gaming because it is connectionless and does not perform error checking or guarantee delivery. This makes it faster, which is critical for real-time applications where a small delay is more problematic than a missing packet."
    },
    {
      "id": 42,
      "topic": "Networking Principles",
      "question": "What is the purpose of logical addressing (IP addresses)?",
      "options": {
        "A": "To identify the physical hardware on a network",
        "B": "To assign a network identity to each device for routing purposes",
        "C": "To manage the speed of data transfer",
        "D": "To encrypt data in transit"
      },
      "correct_answer": "B",
      "explanation": "Logical addressing (IP) assigns an Internet Protocol address to each device connected to a network. Routers use IP addresses to make packet-forwarding decisions, guiding data to its correct destination."
    },
    {
      "id": 43,
      "topic": "Networking Principles",
      "question": "What is a MAC address used for?",
      "options": {
        "A": "Routing packets across different networks",
        "B": "Local delivery of data packages using hardware-level identification",
        "C": "Assigning domain names to websites",
        "D": "Encrypting wireless transmissions"
      },
      "correct_answer": "B",
      "explanation": "A MAC (Media Access Control) address is a physical address assigned to all network interface cards (NICs). It is used for local delivery of data packages within a network segment."
    },
    {
      "id": 44,
      "topic": "Networking Principles - SDN",
      "question": "What is the core principle of Software-Defined Networking (SDN)?",
      "options": {
        "A": "Combining hardware and software into a single device",
        "B": "The separation of control and data planes, allowing centralized management via programmable systems",
        "C": "Replacing all hardware with software simulations",
        "D": "Increasing bandwidth by adding more physical cables"
      },
      "correct_answer": "B",
      "explanation": "SDN involves the separation of the control plane (software making decisions) from the data plane (hardware forwarding traffic). This allows managing the entire network centrally via programmable network management systems."
    },
    {
      "id": 45,
      "topic": "Network Topology",
      "question": "In a Star topology, what happens if the central device fails?",
      "options": {
        "A": "Only one node fails",
        "B": "The network automatically reroutes traffic",
        "C": "The entire network fails because all nodes depend on the central device",
        "D": "Nothing; the network continues to operate"
      },
      "correct_answer": "C",
      "explanation": "In a Star topology, the central device (hub or switch) is a single point of failure. If it fails, the entire network goes down because all nodes communicate through it. This is a key disadvantage of star topology."
    },
    {
      "id": 46,
      "topic": "Network Topology",
      "question": "What is the primary advantage of a Star topology for fault identification?",
      "options": {
        "A": "Failures are impossible in a star topology",
        "B": "If there is a problem in one link, only that one node fails, making it easy to identify",
        "C": "All failures are reported to a central server automatically",
        "D": "Star topology has built-in redundancy"
      },
      "correct_answer": "B",
      "explanation": "A key advantage of star topology is easy fault identification. If a single link fails, only that one connected node is affected, while the rest of the network continues to operate normally."
    },
    {
      "id": 47,
      "topic": "Network Topology",
      "question": "What is the main disadvantage of Bus topology?",
      "options": {
        "A": "High installation cost",
        "B": "High vulnerability to errors (single point of failure), data collisions, and low scalability",
        "C": "Requires complex switching equipment",
        "D": "Cannot support wireless devices"
      },
      "correct_answer": "B",
      "explanation": "Bus topology is characterized by high vulnerability to errors (the entire network fails if the bus cable fails), data collisions (since all nodes share one medium), and low scalability due to limited cable length."
    },
    {
      "id": 48,
      "topic": "Network Topology",
      "question": "How does data travel in a Ring topology by default?",
      "options": {
        "A": "In all directions simultaneously",
        "B": "In one direction (unidirectional), though dual-ring allows bidirectional transfer",
        "C": "Directly from source to destination",
        "D": "Through a central hub"
      },
      "correct_answer": "B",
      "explanation": "In a Ring topology, data transmission occurs in one direction (unidirectional). A dual-ring topology configuration allows for bidirectional transfer and provides redundancy."
    },
    {
      "id": 49,
      "topic": "Network Topology",
      "question": "Which topology is preferred for core network design and WAN backbone systems due to maximum redundancy?",
      "options": {
        "A": "Star topology",
        "B": "Bus topology",
        "C": "Ring topology",
        "D": "Mesh topology"
      },
      "correct_answer": "D",
      "explanation": "Mesh topology maximizes redundancy and reliability by providing multiple paths between nodes. In a full-mesh, each node is directly connected to every other node, making it the preferred choice for critical core networks and WAN backbones."
    },
    {
      "id": 50,
      "topic": "Network Topology",
      "question": "What is a Hybrid topology?",
      "options": {
        "A": "A topology that uses only wireless connections",
        "B": "A topology that combines features of two or more other topologies based on practical needs",
        "C": "A topology used only in cloud environments",
        "D": "A topology where only one device can transmit at a time"
      },
      "correct_answer": "B",
      "explanation": "A Hybrid topology combines features of other types depending on practical needs. A common example is a 'star of stars' used in enterprise networks, combining the benefits of different topologies."
    },
    {
      "id": 51,
      "topic": "LANs and WANs",
      "question": "What is the key characteristic of a LAN compared to a WAN?",
      "options": {
        "A": "LAN covers larger geographic areas than WAN",
        "B": "LAN is privately owned, covers a small area, and provides fast data transfer with negligible latency",
        "C": "LAN requires satellite communication links",
        "D": "LAN is always wireless"
      },
      "correct_answer": "B",
      "explanation": "A LAN (Local Area Network) is a private network located inside a small geographic region, allowing fast data transfers with negligible latency. WANs, by contrast, cover large geographic areas with higher-latency links."
    },
    {
      "id": 52,
      "topic": "LANs and WANs",
      "question": "Which routing protocol is primarily used for inter-domain routing across the Internet (WAN)?",
      "options": {
        "A": "OSPF",
        "B": "IS-IS",
        "C": "RIP",
        "D": "BGP"
      },
      "correct_answer": "D",
      "explanation": "BGP (Border Gateway Protocol) is primarily used for inter-domain routing on the Internet, determining how data is routed between different autonomous systems. OSPF and IS-IS are used for internal network routing."
    },
    {
      "id": 53,
      "topic": "MANs",
      "question": "What technologies are typical MAN implementations based on?",
      "options": {
        "A": "Dial-up modems and coaxial cables",
        "B": "Fiber backbones, SONET/SDH connections, and ring structures",
        "C": "Satellite-only connections",
        "D": "Twisted pair copper wiring exclusively"
      },
      "correct_answer": "B",
      "explanation": "Typical MAN implementations include fiber backbones, SONET/SDH connections, and ring structures. These provide the high performance, fault tolerance, and reliability required for metropolitan-scale networks."
    },
    {
      "id": 54,
      "topic": "Internet Architecture",
      "question": "What is the 'end-to-end principle' of the Internet?",
      "options": {
        "A": "The Internet manages all routing complexity at the center",
        "B": "The Internet does not complicate the routing of packets, leaving most intelligence and operations to the endpoints",
        "C": "Data must travel from end to end without any intermediate routers",
        "D": "Only end-user devices can connect to the Internet"
      },
      "correct_answer": "B",
      "explanation": "According to the end-to-end principle, the Internet keeps routing simple and leaves most operations to the endpoints. This design choice allowed the Internet to grow and evolve rapidly."
    },
    {
      "id": 55,
      "topic": "Network Media - Cables",
      "question": "What are the three main types of cables used in networking?",
      "options": {
        "A": "Coaxial, HDMI, and USB",
        "B": "Copper twisted-pair, fiber optic, and coaxial",
        "C": "Category 5, Category 6, and Category 7",
        "D": "Single-mode, multi-mode, and hybrid"
      },
      "correct_answer": "B",
      "explanation": "The three main types of network cables are copper twisted-pair (Ethernet), fiber optic, and coaxial. Each has distinct advantages, limitations, and typical use cases."
    },
    {
      "id": 56,
      "topic": "Network Media - Cables",
      "question": "What connector is used for twisted-pair Ethernet cables?",
      "options": {
        "A": "LC connector",
        "B": "SC connector",
        "C": "RJ-45 connector (8P8C)",
        "D": "BNC connector"
      },
      "correct_answer": "C",
      "explanation": "The RJ-45 connector (also called the 8-position modular connector or 8P8C connector) is the standard connector used for twisted-pair Ethernet cables."
    },
    {
      "id": 57,
      "topic": "Network Media - Cables",
      "question": "What Ethernet standard governs twisted-pair cable connections?",
      "options": {
        "A": "IEEE 802.11",
        "B": "IEEE 802.3",
        "C": "IEEE 802.2",
        "D": "IEEE 802.1"
      },
      "correct_answer": "B",
      "explanation": "IEEE 802.3 is the standard for Ethernet, governing twisted-pair cable connections and specifications for wired LAN communications."
    },
    {
      "id": 58,
      "topic": "Network Transmitters",
      "question": "What mechanism do copper Ethernet transmitters use to reduce electromagnetic interference (EMI)?",
      "options": {
        "A": "Beamforming",
        "B": "Line coding only",
        "C": "Differential signaling, where two wires carry the original and inverted voltage",
        "D": "Frequency hopping"
      },
      "correct_answer": "C",
      "explanation": "Copper Ethernet transmitters use differential signaling to reduce EMI. Two wires carry the signal: one with the original voltage and one with the inverted voltage, so noise picked up equally on both wires cancels out."
    },
    {
      "id": 59,
      "topic": "Network Transmitters",
      "question": "What type of light source do LED transmitters use in fiber optics, and for what application?",
      "options": {
        "A": "Lasers for long-distance single-mode fiber",
        "B": "LEDs for multi-mode fiber (MMF) over shorter distances up to 2km",
        "C": "Infrared for satellite communication",
        "D": "UV light for underwater cables"
      },
      "correct_answer": "B",
      "explanation": "LED Transmitters are typically used for Multi-mode fiber (MMF) over shorter distances (up to 2km). They are cost-effective but have lower bandwidth compared to laser transmitters."
    },
    {
      "id": 60,
      "topic": "Network Transmitters",
      "question": "What is the function of the 'Encoder' component in a transmitter?",
      "options": {
        "A": "Boosts the signal strength",
        "B": "Converts data into a specific pattern to ensure clock synchronization",
        "C": "Maps bits onto physical signal characteristics",
        "D": "Removes unwanted noise from the signal"
      },
      "correct_answer": "B",
      "explanation": "The Encoder converts data into a specific pattern (e.g., 8b/10b encoding) to ensure clock synchronization between transmitter and receiver."
    },
    {
      "id": 61,
      "topic": "Network Transmitters",
      "question": "What is an SFP (Small Form-factor Pluggable) module?",
      "options": {
        "A": "A type of fiber optic cable",
        "B": "A hot-swappable transceiver housing transmitters and receivers in modern switches and routers",
        "C": "A software protocol for managing transmitters",
        "D": "A power supply unit for network devices"
      },
      "correct_answer": "B",
      "explanation": "SFP (Small Form-factor Pluggable) modules are hot-swappable transceivers used in modern enterprise networking equipment (switches and routers) that house the transmitter and receiver components."
    },
    {
      "id": 62,
      "topic": "Network Transmitters",
      "question": "What is QSFP and what speeds does it support?",
      "options": {
        "A": "Quarter SFP, supporting 1Gbps",
        "B": "Quad SFP, supporting 40/100Gbps using four lanes of transmission",
        "C": "Quick SFP, supporting 10Gbps",
        "D": "Quantum SFP, supporting terabit speeds"
      },
      "correct_answer": "B",
      "explanation": "QSFP stands for 'Quad' SFP, using four lanes of transmission simultaneously to support 40/100Gbps speeds, making it suitable for high-speed data center interconnects."
    },
    {
      "id": 63,
      "topic": "Hubs",
      "question": "What is the fundamental operational characteristic of a Hub?",
      "options": {
        "A": "It forwards data only to the intended recipient",
        "B": "It forwards electrical signals to all ports, placing all connected devices in one collision domain",
        "C": "It operates at Layer 3 and routes packets between networks",
        "D": "It filters traffic based on MAC addresses"
      },
      "correct_answer": "B",
      "explanation": "A Hub is a multiport device that forwards electrical signals to all ports. All devices connected to a hub are in the same collision domain and share the total bandwidth."
    },
    {
      "id": 64,
      "topic": "Routers",
      "question": "At which OSI layer does a Router operate?",
      "options": {
        "A": "Layer 1 (Physical)",
        "B": "Layer 2 (Data Link)",
        "C": "Layer 3 (Network)",
        "D": "Layer 4 (Transport)"
      },
      "correct_answer": "C",
      "explanation": "A Router performs network layer functions (Layer 3) and manages traffic flowing from one network to another. It manages IP routing tables and uses routing protocols like RIP, OSPF, and BGP."
    },
    {
      "id": 65,
      "topic": "Routers",
      "question": "What is NAT (Network Address Translation) as performed by routers?",
      "options": {
        "A": "Converting domain names to IP addresses",
        "B": "Enabling many devices to communicate over the internet through the router's single public IP address",
        "C": "Translating between IPv4 and IPv6 addresses",
        "D": "Converting digital signals to analog for WAN transmission"
      },
      "correct_answer": "B",
      "explanation": "Network Address Translation (NAT) is a router function that enables many devices on a private network to communicate over the internet through the router's single public IP address."
    },
    {
      "id": 66,
      "topic": "Bridges",
      "question": "At which OSI layer does a Bridge operate, and what addressing does it use?",
      "options": {
        "A": "Layer 3, using IP addresses",
        "B": "Layer 2 (Data Link), using MAC addresses",
        "C": "Layer 1 (Physical), using electrical signals",
        "D": "Layer 4 (Transport), using port numbers"
      },
      "correct_answer": "B",
      "explanation": "A Bridge operates at the Data Link Layer (Layer 2) and uses MAC addresses to manage data frame transmission between network segments, building a bridging table based on source MAC addresses."
    },
    {
      "id": 67,
      "topic": "Bridges",
      "question": "What protocol do Bridges use to prevent network loops?",
      "options": {
        "A": "BGP (Border Gateway Protocol)",
        "B": "TCP (Transmission Control Protocol)",
        "C": "STP (Spanning Tree Protocol)",
        "D": "DNS (Domain Name System)"
      },
      "correct_answer": "B",
      "explanation": "Bridges use Spanning Tree Protocol (STP) to prevent network loops. Without STP, bridges could create broadcast storms that would paralyze the network."
    },
    {
      "id": 68,
      "topic": "Gateways",
      "question": "What is the primary function of a Gateway in networking?",
      "options": {
        "A": "To increase network speed",
        "B": "To manage traffic between different networks that use different technologies and/or protocols",
        "C": "To store data for multiple networks",
        "D": "To connect devices within the same network"
      },
      "correct_answer": "B",
      "explanation": "A Gateway manages traffic between different networks that use different technologies and/or protocols. Unlike routers (same-protocol networks) and bridges (same-network segments), gateways handle interoperability between fundamentally different kinds of networks."
    },
    {
      "id": 69,
      "topic": "Grid Computing",
      "question": "What is the core definition of Grid Computing?",
      "options": {
        "A": "A single powerful computer rented to multiple users",
        "B": "A distributed computing system where resources are available via a common interface regardless of geographic location and hardware",
        "C": "A cloud service provided by a single vendor",
        "D": "A network topology for data centers"
      },
      "correct_answer": "B",
      "explanation": "Grid computing is defined as a distributed computing system in which resources (processing, storage, and data) are available to users via a common interface irrespective of geographic location and underlying hardware, creating a 'virtual supercomputer'."
    },
    {
      "id": 70,
      "topic": "Grid Computing",
      "question": "How is a Grid different from a cluster of machines on a LAN?",
      "options": {
        "A": "A grid uses faster processors",
        "B": "A grid is heterogeneous, geographically dispersed, and decentralized, whereas a cluster is homogeneous and local",
        "C": "A cluster is distributed while a grid is centralized",
        "D": "There is no difference between a grid and a cluster"
      },
      "correct_answer": "B",
      "explanation": "Unlike a cluster of similar machines on a LAN, a grid is heterogeneous (diverse hardware/OS), geographically dispersed (across cities/continents), and decentralized (no single authority governs operations)."
    },
    {
      "id": 71,
      "topic": "Grid Computing",
      "question": "What is a Virtual Organization (VO) in the context of Grid Computing?",
      "options": {
        "A": "A simulated company in a virtual reality environment",
        "B": "A dynamic assembly of individuals or institutions collaborating to solve a problem by pooling resources",
        "C": "A software company that develops grid middleware",
        "D": "The management layer of a single computing cluster"
      },
      "correct_answer": "B",
      "explanation": "A Virtual Organization (VO) in grid computing is a dynamic assembly of individuals or institutions who collaborate to solve a particular problem, pooling their computing and storage resources from their local servers."
    },
    {
      "id": 72,
      "topic": "Grid Computing - Architecture",
      "question": "What architectural design model does Grid Computing use to connect heterogeneous machines?",
      "options": {
        "A": "The Star Model",
        "B": "The Hourglass Model",
        "C": "The Pyramid Model",
        "D": "The Ring Model"
      },
      "correct_answer": "B",
      "explanation": "Grid computing uses the Hourglass architectural design, which abstracts away from lower-level implementation details, defines essential communication protocols at the narrow waist, and then supports a wide array of applications at the top."
    },
    {
      "id": 73,
      "topic": "Grid Computing - Architecture",
      "question": "What is the role of the Fabric Layer in Grid Computing architecture?",
      "options": {
        "A": "It manages user authentication",
        "B": "It comprises the actual computing resources (computers, storage) at the bottommost level",
        "C": "It provides directory services for finding idle computers",
        "D": "It hosts the user-facing applications"
      },
      "correct_answer": "B",
      "explanation": "The Fabric Layer is the bottommost level of the grid architecture, comprising the actual computing resources in the form of computers (from laptops to clusters) and storage systems interconnected by the fabric network."
    },
    {
      "id": 74,
      "topic": "Grid Computing - Architecture",
      "question": "What is the Grid Security Infrastructure (GSI) and what key feature does it provide?",
      "options": {
        "A": "A firewall for grid networks",
        "B": "An authentication protocol that allows a user to 'log in once' and use many remote nodes without entering passwords each time",
        "C": "An encryption standard for data at rest",
        "D": "A virus scanning tool for grid environments"
      },
      "correct_answer": "B",
      "explanation": "GSI (Grid Security Infrastructure) is an authentication protocol in the Connectivity Layer. Its essential feature is Single Sign-On: a user authenticates once and can use many remote computing nodes without entering passwords repeatedly."
    },
    {
      "id": 75,
      "topic": "Grid Computing - Architecture",
      "question": "What distinguishes the Collective Layer from the Resource Layer in Grid Computing?",
      "options": {
        "A": "The Collective Layer is slower than the Resource Layer",
        "B": "The Resource Layer manages a particular node; the Collective Layer sees the whole grid as an entity and handles directory services and brokering",
        "C": "The Collective Layer handles physical hardware; the Resource Layer handles software",
        "D": "There is no distinction between the two layers"
      },
      "correct_answer": "B",
      "explanation": "The Resource Layer concerns itself with a particular node (starting jobs, monitoring), while the Collective Layer sees the whole grid as an entity. The Collective Layer handles directory services (finding idle computers), resource brokering, and replication."
    },
    {
      "id": 76,
      "topic": "Grid Computing - Types",
      "question": "What is a 'Scavenging Grid'?",
      "options": {
        "A": "A grid that searches for and deletes unused data",
        "B": "A grid that uses surplus CPU cycles when no one is actively working on a machine",
        "C": "A grid specifically designed for data storage",
        "D": "A grid that reuses old hardware"
      },
      "correct_answer": "B",
      "explanation": "Scavenging Grids use the surplus CPU cycles of machines when they are idle (when no one is actively using them). Folding@home is a classic example of this concept applied at scale."
    },
    {
      "id": 77,
      "topic": "Grid Computing - Middleware",
      "question": "What is the most widely used Grid Middleware, and what does it provide?",
      "options": {
        "A": "gLite, providing only security features",
        "B": "Globus Toolkit, providing standardized libraries and utilities for security, resource management, and other tasks",
        "C": "OpenStack, providing cloud-only virtualization",
        "D": "Apache Hadoop, providing data storage management"
      },
      "correct_answer": "B",
      "explanation": "The Globus Toolkit is the most widely used Grid Middleware, providing a collection of standardized libraries and utilities for security, resource management, and other tasks. It acts as the 'glue' that abstracts away underlying systems."
    },
    {
      "id": 78,
      "topic": "Grid Computing - Security",
      "question": "What is 'Sandboxing' in Grid Computing security?",
      "options": {
        "A": "Storing data in isolated sand-like containers",
        "B": "Running user code in isolation in a restricted environment so it cannot compromise the host system's security",
        "C": "Testing new grid software before deployment",
        "D": "A backup mechanism for grid data"
      },
      "correct_answer": "B",
      "explanation": "Sandboxing is a security countermeasure where a user's code runs in isolation in a restricted environment. This prevents malicious or buggy code from compromising the security of the host machine's system."
    },
    {
      "id": 79,
      "topic": "Grid vs Cloud Computing",
      "question": "What is the key philosophical difference between Grid Computing and Cloud Computing?",
      "options": {
        "A": "Grid computing is faster than cloud computing",
        "B": "Grid is collaborative sharing of existing resources; Cloud is providing resources as an on-demand service",
        "C": "Cloud is decentralized; Grid is centralized",
        "D": "Grid only handles storage; Cloud only handles computing"
      },
      "correct_answer": "B",
      "explanation": "Grid computing's philosophy is collaborative sharing of existing resources among institutions. Cloud computing's philosophy is providing resources as a service (on-demand), typically through a commercial pay-as-you-go model."
    },
    {
      "id": 80,
      "topic": "Grid vs Cloud Computing",
      "question": "How does the control model differ between Grid and Cloud Computing?",
      "options": {
        "A": "Grid is centralized; Cloud is decentralized",
        "B": "Grid is decentralized (Virtual Organizations); Cloud is centralized (Provider-owned like AWS/Azure)",
        "C": "Both are decentralized",
        "D": "Both are centralized"
      },
      "correct_answer": "B",
      "explanation": "Grid Computing is decentralized, managed by Virtual Organizations. Cloud Computing is centralized, controlled by a single provider-owned infrastructure like AWS or Azure."
    },
    {
      "id": 81,
      "topic": "Grid Computing - Applications",
      "question": "What is the Worldwide LHC Computing Grid (WLCG) used for?",
      "options": {
        "A": "Weather forecasting for climate research",
        "B": "Processing data for thousands of physicists in High-Energy Physics",
        "C": "Financial modeling for banks",
        "D": "Protein folding simulations"
      },
      "correct_answer": "B",
      "explanation": "The WLCG (Worldwide LHC Computing Grid) is the largest computing grid in the world, used for High-Energy Physics to process the enormous amounts of data generated by the Large Hadron Collider at CERN."
    },
    {
      "id": 82,
      "topic": "Grid Computing - Applications",
      "question": "What does Folding@home use grid computing for?",
      "options": {
        "A": "Financial risk assessment",
        "B": "Climate weather modeling",
        "C": "Simulating protein folding to aid research on diseases like Alzheimer's and COVID-19",
        "D": "Training artificial intelligence models"
      },
      "correct_answer": "C",
      "explanation": "Folding@home uses grid computing power (scavenged CPU cycles from volunteers' computers) to simulate protein folding, which helps researchers understand and combat diseases like Alzheimer's and COVID-19."
    },
    {
      "id": 83,
      "topic": "Layered Protocol Design",
      "question": "What is the most important concept behind the idea of layered protocol design?",
      "options": {
        "A": "Speed optimization",
        "B": "Abstraction, which allows each layer to operate independently without knowing the implementation details of other layers",
        "C": "Physical cable management",
        "D": "Cost reduction"
      },
      "correct_answer": "B",
      "explanation": "Abstraction is the most important concept behind layered protocol design. It enables the top layer (e.g., a web browser) to be completely unaware of how it connects to the internet (Wi-Fi, Ethernet, or 5G)."
    },
    {
      "id": 84,
      "topic": "Layered Protocol Design",
      "question": "How do layers communicate with each other in the layered protocol model?",
      "options": {
        "A": "Each layer communicates with all other layers simultaneously",
        "B": "Each layer communicates horizontally with its 'peer' layer on the other computer",
        "C": "Layers only communicate with the layer immediately above them",
        "D": "Communication only occurs at the Physical Layer"
      },
      "correct_answer": "B",
      "explanation": "In the layered model, each layer communicates horizontally with its 'peer' layer on the other computer (e.g., Computer A's Transport Layer talks to Computer B's Transport Layer), even though physically the data travels down and then up the stack."
    },
    {
      "id": 85,
      "topic": "Layered Protocol Design - Benefits",
      "question": "How does the layered approach benefit troubleshooting?",
      "options": {
        "A": "It automatically fixes network problems",
        "B": "Engineers can isolate problems to a specific layer without checking the entire system",
        "C": "It prevents problems from occurring",
        "D": "It requires only one person to manage the entire network"
      },
      "correct_answer": "B",
      "explanation": "The layered approach enables simplified troubleshooting. Engineers can isolate problems to a specific layer. For example, if ping works but a website fails, the problem is likely at the Application Layer."
    },
    {
      "id": 86,
      "topic": "Layered Protocol Design - Benefits",
      "question": "What is 'Interoperability' as a benefit of the layered approach?",
      "options": {
        "A": "The ability to run multiple applications on one server",
        "B": "The ability to connect hardware or software from different vendors, as long as each implements the standard protocols for its layer",
        "C": "The ability to increase network speed at any time",
        "D": "The ability to use the same cable for multiple network types"
      },
      "correct_answer": "B",
      "explanation": "Interoperability is the ability to connect hardware/software from different vendors. As long as a router correctly implements the Internet Layer protocols, it can route data from any manufacturer's computer."
    },
    {
      "id": 87,
      "topic": "Layered Protocol Design - Disadvantages",
      "question": "What is the 'Overhead' problem in layered protocol design?",
      "options": {
        "A": "Layers require expensive hardware",
        "B": "Headers added by each layer consume bandwidth; for very short transmissions, headers may take more space than the actual data",
        "C": "Layers add excessive processing time",
        "D": "The Physical Layer uses too much power"
      },
      "correct_answer": "B",
      "explanation": "Overhead is a disadvantage of layered design. Each layer adds a header, consuming bandwidth. In extreme cases, for very short transmissions, the combined headers from all layers may occupy more space than the actual data payload."
    },
    {
      "id": 88,
      "topic": "TCP/IP Application Layer",
      "question": "What protocols does the TCP/IP Application Layer handle?",
      "options": {
        "A": "IP, ICMP, and ARP",
        "B": "TCP and UDP",
        "C": "DNS (resolves domain names) and HTTP (transfers web pages)",
        "D": "Ethernet and Wi-Fi"
      },
      "correct_answer": "C",
      "explanation": "The TCP/IP Application Layer is the closest to the user and handles high-level protocols like DNS (which resolves domain names into IP addresses) and HTTP (the protocol used to transfer web pages)."
    },
    {
      "id": 89,
      "topic": "TCP/IP Network Access Layer",
      "question": "What algorithm does the TCP/IP Network Access Layer use for error checking?",
      "options": {
        "A": "AES Encryption",
        "B": "MD5 Hashing",
        "C": "Cyclical Redundancy Check (CRC)",
        "D": "SHA-256"
      },
      "correct_answer": "C",
      "explanation": "The Network Access Layer uses MAC Addresses for hardware identification and performs error checking using the Cyclical Redundancy Check (CRC) algorithm to detect errors in transmitted frames."
    },
    {
      "id": 90,
      "topic": "ISO/OSI Reference Model",
      "question": "What is the primary aim of the ISO/OSI Reference Model?",
      "options": {
        "A": "To define specific hardware for network devices",
        "B": "To establish a universal language for network communication, ensuring seamless interaction between hardware and software from different manufacturers",
        "C": "To replace the TCP/IP protocol suite",
        "D": "To set maximum speeds for different network types"
      },
      "correct_answer": "B",
      "explanation": "The primary aim of the ISO/OSI reference model is to establish a universal language for network communication to ensure seamless interaction between hardware and software components produced by different manufacturers."
    },
    {
      "id": 91,
      "topic": "ISO/OSI Reference Model",
      "question": "Which layers are known as 'Upper Layers' in the OSI model and what do they deal with?",
      "options": {
        "A": "L1-L3, dealing with physical transmission",
        "B": "L5-L7, dealing with application-related issues like user interface, data format, and session establishment",
        "C": "L3-L5, dealing with routing and transport",
        "D": "L1-L4, dealing with all network operations"
      },
      "correct_answer": "B",
      "explanation": "Layers L7-L5 are known as 'Upper Layers' and deal with application-related issues such as user interface, data format (encoding/decoding), and establishing/managing connections."
    },
    {
      "id": 92,
      "topic": "IEEE 802 Reference Model",
      "question": "Which OSI layers does the IEEE 802 Reference Model specifically address?",
      "options": {
        "A": "All seven layers",
        "B": "Only the Network Layer",
        "C": "The bottom two layers: Data Link Layer and Physical Layer",
        "D": "The top three layers: Application, Presentation, and Session"
      },
      "correct_answer": "C",
      "explanation": "The IEEE 802 Reference Model was developed to standardize LANs and MANs and specifically deals with only the bottom two OSI layers: the Data Link Layer and the Physical Layer."
    },
    {
      "id": 93,
      "topic": "IEEE 802 Reference Model",
      "question": "What is the greatest achievement of the IEEE 802 model regarding the Data Link Layer?",
      "options": {
        "A": "It merged the Data Link and Physical layers",
        "B": "It partitioned the OSI Data Link Layer into two sub-layers: LLC and MAC",
        "C": "It added a new security sub-layer",
        "D": "It replaced the Data Link Layer with a new layer"
      },
      "correct_answer": "B",
      "explanation": "The greatest achievement of the IEEE 802 model is the partitioning of the OSI Data Link Layer into two sub-layers: Logical Link Control (LLC) and Media Access Control (MAC), creating a flexible architecture."
    },
    {
      "id": 94,
      "topic": "IEEE 802 Reference Model",
      "question": "What is the role of the LLC (Logical Link Control) sub-layer?",
      "options": {
        "A": "It determines how devices access physical media to prevent collisions",
        "B": "It serves as a common gateway for the Network Layer, handling flow control and error reporting, hiding hardware specifics from software above",
        "C": "It manages MAC addresses for hardware identification",
        "D": "It converts digital signals to analog"
      },
      "correct_answer": "B",
      "explanation": "The LLC sub-layer (defined by IEEE 802.2) is located above the MAC layer and serves as a common gateway for the Network Layer. It handles flow control and error reporting, acting as a 'translator' that hides hardware specifics from the software above."
    },
    {
      "id": 95,
      "topic": "IEEE 802 Reference Model",
      "question": "What is the role of the MAC (Media Access Control) sub-layer?",
      "options": {
        "A": "It handles application-level protocols",
        "B": "It determines how multiple devices access the communication media to prevent collisions and handles hardware addressing",
        "C": "It manages routing tables for packet forwarding",
        "D": "It encrypts data before transmission"
      },
      "correct_answer": "B",
      "explanation": "The MAC sub-layer determines how multiple devices access shared communication media to prevent collisions. It also handles addressing and identification of communicating devices using hardware (physical/MAC) addresses."
    },
    {
      "id": 96,
      "topic": "Network Communication",
      "question": "What are the four key steps in the Information Transfer Process (Encapsulation) described in the document?",
      "options": {
        "A": "Encryption, Compression, Transmission, Decompression",
        "B": "Segmentation, Addressing, Transmission, Decapsulation",
        "C": "Encoding, Modulation, Amplification, Filtering",
        "D": "Routing, Switching, Bridging, Forwarding"
      },
      "correct_answer": "B",
      "explanation": "The Information Transfer Process involves: Segmentation (splitting data into packets), Addressing (adding IP/MAC headers), Transmission (packets travel independently), and Decapsulation (stripping headers at the destination and checking integrity)."
    },
    {
      "id": 97,
      "topic": "Network Communication Media",
      "question": "What are the two main categories of Network Communication Media?",
      "options": {
        "A": "Digital and Analog media",
        "B": "Guided (Wired) and Unguided (Wireless) media",
        "C": "Fast and Slow media",
        "D": "Copper and Fiber media"
      },
      "correct_answer": "B",
      "explanation": "Network communication media is divided into two main categories: Guided/Wired Media (uses physical conductors to guide signals) and Unguided/Wireless Media (transmits data using radio signals without physical media)."
    },
    {
      "id": 98,
      "topic": "Guided Media - Twisted Pair",
      "question": "What is the purpose of twisting wire pairs in a Twisted-Pair cable?",
      "options": {
        "A": "To increase cable strength",
        "B": "To minimize electromagnetic interference (EMI) and crosstalk",
        "C": "To reduce the weight of the cable",
        "D": "To allow multiple signals on one cable"
      },
      "correct_answer": "B",
      "explanation": "Wires in twisted-pair cables are twisted together specifically to minimize electromagnetic interference (EMI) and crosstalk (interference between adjacent wire pairs). The twisting causes the interference to cancel itself out."
    },
    {
      "id": 99,
      "topic": "Guided Media - Twisted Pair",
      "question": "What is the difference between UTP and STP cables?",
      "options": {
        "A": "UTP is faster; STP is slower",
        "B": "UTP is unshielded and prone to noise; STP has aluminum foil shielding protecting from external EMI",
        "C": "UTP is used outdoors; STP is used indoors",
        "D": "UTP supports wireless signals; STP supports wired only"
      },
      "correct_answer": "B",
      "explanation": "UTP (Unshielded Twisted-Pair) is the most widely used LAN cable, flexible and cheap but prone to noise. STP (Shielded Twisted-Pair) has aluminum foil shielding to protect from external EMI, making it popular in industrial settings."
    },
    {
      "id": 100,
      "topic": "Guided Media - Twisted Pair",
      "question": "What are the speed and frequency specifications of Cat6a cable?",
      "options": {
        "A": "1 Gbps at 100 MHz over 200 meters",
        "B": "10 Gbps at 500 MHz over 100 meters",
        "C": "25 Gbps at 2000 MHz over 30 meters",
        "D": "100 Gbps at 1000 MHz over 50 meters"
      },
      "correct_answer": "B",
      "explanation": "Cat6a is capable of 10 Gbps at 500 MHz over 100 meters. It continues to be the backbone of most modern LANs."
    },
    {
      "id": 101,
      "topic": "Guided Media - Twisted Pair",
      "question": "What is PoE (Power over Ethernet) and what IEEE standard governs the latest version?",
      "options": {
        "A": "Power over Ethernet delivers up to 15W; governed by IEEE 802.3af",
        "B": "Power over Ethernet delivers up to 90W; governed by IEEE 802.3bt",
        "C": "Power over Ethernet delivers up to 60W; governed by IEEE 802.3at",
        "D": "Power over Ethernet delivers up to 120W; governed by IEEE 802.3cd"
      },
      "correct_answer": "B",
      "explanation": "PoE (Power over Ethernet) allows twisted-pair cables to deliver both data and electrical power. The latest standard, IEEE 802.3bt, delivers up to 90W, eliminating the need for separate power cables for devices like Wi-Fi 7 access points and 4K CCTV cameras."
    },
    {
      "id": 102,
      "topic": "Guided Media - Coaxial",
      "question": "What modern standard (as of 2026) enables coaxial cables to deliver symmetrical 10 Gbps download and 6 Gbps upload speeds?",
      "options": {
        "A": "DOCSIS 3.0",
        "B": "DOCSIS 3.1",
        "C": "DOCSIS 4.0",
        "D": "DOCSIS 5.0"
      },
      "correct_answer": "C",
      "explanation": "DOCSIS 4.0 (as of 2026) enables coaxial cables to deliver symmetrical throughput of 10 Gbps download and 6 Gbps upload speeds, significantly extending their lifespan in cable internet deployments."
    },
    {
      "id": 103,
      "topic": "Guided Media - Fiber Optic",
      "question": "What is the core diameter of Single Mode Fiber (SMF) and what is it used for?",
      "options": {
        "A": "50 microns; used for short distances in data centers",
        "B": "~9 microns; uses a laser for long distances over 1 km due to reduced signal attenuation",
        "C": "62.5 microns; used with LEDs for medium distances",
        "D": "25 microns; used for satellite communication"
      },
      "correct_answer": "B",
      "explanation": "Single Mode Fiber (SMF) utilizes a thin core with a diameter of approximately 9 microns and uses a laser light source. It is used for long distances (greater than 1 kilometer) due to its reduced signal attenuation."
    },
    {
      "id": 104,
      "topic": "Guided Media - Fiber Optic",
      "question": "What is innovative about Hollow Core Fibers?",
      "options": {
        "A": "They use copper instead of glass",
        "B": "They use air instead of glass to transport light pulses, reducing latency by 30%",
        "C": "They can carry electrical current along with light",
        "D": "They are made from recycled materials"
      },
      "correct_answer": "B",
      "explanation": "Hollow Core Fibers use air (instead of glass or silica) to transport light pulses. As of 2026, they reduce latency by 30%, which is crucial for applications like high-frequency trading (HFT) and AI clusters."
    },
    {
      "id": 105,
      "topic": "Unguided Media - Satellite",
      "question": "What is the approximate altitude and latency of LEO (Low Earth Orbit) satellites like Starlink?",
      "options": {
        "A": "36,000 km altitude; latency greater than 500ms",
        "B": "550 km altitude; latency less than 20 ms",
        "C": "2,000 km altitude; latency around 100 ms",
        "D": "300 km altitude; latency less than 5 ms"
      },
      "correct_answer": "B",
      "explanation": "LEO satellites like Starlink orbit at approximately 550 km altitude, providing low latency (under 20 ms), which is far better than GEO satellites and enables real-time applications for remote areas."
    },
    {
      "id": 106,
      "topic": "Unguided Media - Satellite",
      "question": "Why are GEO (Geosynchronous) satellites unsuitable for real-time applications?",
      "options": {
        "A": "They have too little bandwidth",
        "B": "They orbit at 36,000 km and suffer from high latency greater than 500ms",
        "C": "They are not stable in orbit",
        "D": "They only work in certain geographic regions"
      },
      "correct_answer": "B",
      "explanation": "GEO satellites orbit at 36,000 km altitude, which causes a propagation delay that results in latency greater than 500ms. This high latency makes them unsuitable for real-time scenarios like online gaming or video conferencing."
    },
    {
      "id": 107,
      "topic": "Unguided Media - Wi-Fi",
      "question": "What are the capabilities of Wi-Fi 7 (802.11be) as of 2026?",
      "options": {
        "A": "Capable of 1 Gbps using the 2.4 GHz band",
        "B": "Capable of 46 Gbps using the 6 GHz band and Multi Link Operation (MLO)",
        "C": "Capable of 10 Gbps using the 5 GHz band only",
        "D": "Capable of 100 Gbps using millimeter wave frequencies"
      },
      "correct_answer": "B",
      "explanation": "Wi-Fi 7 (802.11be) is fully functional as of 2026 and is capable of 46 Gbps using the 6 GHz band and Multi Link Operation (MLO), which allows devices to transfer and receive information across multiple frequencies simultaneously."
    },
    {
      "id": 108,
      "topic": "Unguided Media - Wi-Fi",
      "question": "What is the main focus of Wi-Fi 8, which began development in 2026?",
      "options": {
        "A": "Maximum speed increase to 100 Gbps",
        "B": "Ultra-reliability, maintaining connection in extreme congestion zones like sports stadiums",
        "C": "Expanding range to cover entire cities",
        "D": "Integration with satellite communication systems"
      },
      "correct_answer": "B",
      "explanation": "Wi-Fi 8 emphasizes 'ultra-reliability' rather than speed. Its goal is to maintain stable connections even in extremely congested environments like sports stadiums."
    },
    {
      "id": 109,
      "topic": "Voice Communication",
      "question": "What does POTS stand for, and what does it describe?",
      "options": {
        "A": "Protocol Over TCP/IP Suite; a modern VoIP standard",
        "B": "Plain Old Telephone Service; the traditional analog telephone system converting sound waves to electrical signals",
        "C": "Power Over Telephone System; a method for powering phones via cable",
        "D": "Packet Optimized Transfer Service; a high-speed packet protocol"
      },
      "correct_answer": "B",
      "explanation": "POTS stands for Plain Old Telephone Service. It refers to the traditional analog telephone system where sound waves are captured by a microphone and converted into an electrical signal that travels over copper wires."
    },
    {
      "id": 110,
      "topic": "Voice Communication",
      "question": "What is PCM (Pulse-Code Modulation) and how often does it typically sample an analog signal?",
      "options": {
        "A": "A compression algorithm; samples 1,000 times per second",
        "B": "A digital conversion process; samples 8,000 to 16,000 times per second",
        "C": "An encryption method; samples 44,100 times per second",
        "D": "A modulation technique; samples 100 times per second"
      },
      "correct_answer": "B",
      "explanation": "PCM (Pulse-Code Modulation) is the conversion process for digital voice. The analog signal is sampled 8,000 to 16,000 times per second and transformed into a binary stream of 0s and 1s."
    },
    {
      "id": 111,
      "topic": "Voice Communication",
      "question": "What is 'Jitter' in the context of voice communication?",
      "options": {
        "A": "Background noise picked up by the microphone",
        "B": "Variations in packet arrival times that can cause robotic-sounding audio or dropped syllables",
        "C": "A language barrier in international calls",
        "D": "The delay introduced by VoIP encoding"
      },
      "correct_answer": "B",
      "explanation": "Jitter refers to variations in packet arrival times. In voice communication, jitter can cause packets to arrive out of order or irregularly, resulting in robotic-sounding audio or dropped syllables."
    },
    {
      "id": 112,
      "topic": "Voice Communication",
      "question": "According to the document, at what latency does voice communication begin to degrade, causing participants to 'talk over' each other?",
      "options": {
        "A": "50ms",
        "B": "100ms",
        "C": "150ms",
        "D": "300ms"
      },
      "correct_answer": "C",
      "explanation": "The document states that even a 150ms delay can cause participants to 'talk over' each other, disrupting the natural flow of conversation. This highlights the latency sensitivity of voice communication."
    },
    {
      "id": 113,
      "topic": "Digital Communication",
      "question": "What is the fundamental difference between digital and analog communication?",
      "options": {
        "A": "Digital uses light; analog uses electricity",
        "B": "Digital transmits information using discrete signals (bits like 0s and 1s); analog uses continuous signals of varying frequency and intensity",
        "C": "Digital is faster but less secure; analog is slower but more secure",
        "D": "Digital is for long distances; analog is for short distances"
      },
      "correct_answer": "B",
      "explanation": "Digital communication transmits information through discrete signals called 'bits' (0s and 1s), while analog communication uses continuous signals of varying frequency and intensity. Bits are more resilient to distortion."
    },
    {
      "id": 114,
      "topic": "Digital Communication",
      "question": "What is EDC (Error Detection and Correction) in digital communication?",
      "options": {
        "A": "A hardware component that amplifies digital signals",
        "B": "Mathematical techniques using algorithms like CRC or FEC to detect and correct transmission mistakes",
        "C": "A protocol for resending lost packets",
        "D": "A hardware diagnostic tool for network cables"
      },
      "correct_answer": "B",
      "explanation": "EDC (Error Detection and Correction) uses mathematical techniques to detect and correct mistakes in transmitted digital data. Algorithms like Cyclical Redundancy Checks (CRC) and Forward Error Correction (FEC) are examples, reducing the need for retransmission."
    },
    {
      "id": 115,
      "topic": "Digital Communication",
      "question": "How does multiplexing technology make digital communication 'Hyperconnected'?",
      "options": {
        "A": "By creating separate physical cables for each user",
        "B": "By allowing different bits to share the same medium through time slot or wavelength allocation",
        "C": "By compressing all data into a single packet",
        "D": "By doubling the speed of each connection"
      },
      "correct_answer": "B",
      "explanation": "Multiplexing allows different messages to share the same physical medium, with each message allocated a specific time slot or specific wavelength of light. This efficiency allowed the Internet and IoT to flourish."
    },
    {
      "id": 116,
      "topic": "Digital Communication",
      "question": "What is a key advantage of digital communication regarding data copying?",
      "options": {
        "A": "Digital data cannot be copied",
        "B": "Digital data can be copied a million times without losing any quality (Perfect Reproducibility)",
        "C": "Digital copies are always smaller than the original",
        "D": "Digital data can only be copied once"
      },
      "correct_answer": "B",
      "explanation": "Perfect Reproducibility is a key advantage of digital communication. Digital data can be copied an unlimited number of times without any degradation in quality, unlike analog signals which lose fidelity with each copy."
    },
    {
      "id": 117,
      "topic": "Radio Communication",
      "question": "What physical phenomenon is at the basis of radio communication?",
      "options": {
        "A": "Light refraction through glass fibers",
        "B": "When alternating electrical current oscillates in an antenna, creating an Electromagnetic Field that propagates at the speed of light",
        "C": "Sound waves converted to electrical pulses",
        "D": "Infrared radiation from heated conductors"
      },
      "correct_answer": "B",
      "explanation": "Radio communication works because when alternating electrical current oscillates in an antenna, it creates an Electromagnetic Field that propagates in space at the speed of light, carrying information encoded in the wave."
    },
    {
      "id": 118,
      "topic": "Radio Communication",
      "question": "What is the characteristic of High Frequency (HF) radio waves?",
      "options": {
        "A": "They penetrate seawater",
        "B": "They bounce off the ionosphere, allowing over-the-horizon communication without satellites",
        "C": "They can carry vast amounts of data but travel short distances",
        "D": "They are used exclusively for satellite communication"
      },
      "correct_answer": "B",
      "explanation": "HF (High Frequency) radio waves bounce off the ionosphere, allowing for over-the-horizon radio communication without the need for satellites. This makes HF useful for long-distance communication."
    },
    {
      "id": 119,
      "topic": "Radio Communication",
      "question": "What modulation standard do modern LTE and 5G protocols use?",
      "options": {
        "A": "Amplitude Modulation (AM)",
        "B": "Frequency Modulation (FM)",
        "C": "Orthogonal Frequency Division Multiplexing (OFDM)",
        "D": "Phase Shift Keying (PSK)"
      },
      "correct_answer": "C",
      "explanation": "Modern LTE and 5G radio protocols use Orthogonal Frequency Division Multiplexing (OFDM), which is a sophisticated modulation technique that splits a radio channel into many sub-channels for efficient data transmission."
    },
    {
      "id": 120,
      "topic": "Radio Communication",
      "question": "What is Software Defined Radio (SDR)?",
      "options": {
        "A": "A radio that can only receive software updates",
        "B": "A radio capable of recognizing free frequencies and automatically moving its operations to avoid congestion",
        "C": "A software application that simulates radio communication",
        "D": "A radio protocol used only in data centers"
      },
      "correct_answer": "B",
      "explanation": "Software Defined Radio (SDR) is capable of recognizing frequencies that are free from congestion and automatically moving its operations to them. Unlike ordinary radios operating on pre-assigned frequencies, SDR is dynamic and flexible."
    },
    {
      "id": 121,
      "topic": "Radio Communication",
      "question": "What is the significance of 'Spectrum Scarcity' as a challenge in radio communication?",
      "options": {
        "A": "There is not enough light spectrum for fiber optics",
        "B": "There is limited radio spectrum (airwaves), leading to congestion and expensive government auctions for frequency licenses",
        "C": "Radio towers occupy too much physical space",
        "D": "Radio signals cannot reach rural areas"
      },
      "correct_answer": "B",
      "explanation": "Spectrum Scarcity is a major challenge because the radio frequency spectrum is a finite, limited resource. As demand for wireless services grows, it leads to congestion and necessitates expensive government auctions to allocate frequency bands."
    },
    {
      "id": 122,
      "topic": "Fourier Analysis",
      "question": "In the context of signal analysis, what does Fourier analysis fundamentally achieve?",
      "options": {
        "A": "It compresses digital data for storage",
        "B": "It decomposes complex signals into their constituent frequency components (sine waves)",
        "C": "It encrypts analog signals for secure transmission",
        "D": "It converts digital data to optical signals"
      },
      "correct_answer": "B",
      "explanation": "Fourier analysis is a mathematical technique that decomposes any complex periodic signal into a sum of simpler sine waves of different frequencies. This is fundamental to understanding signal bandwidth and filtering in communications."
    },
    {
      "id": 123,
      "topic": "Channel Characteristics",
      "question": "What is 'Attenuation' in the context of signal transmission?",
      "options": {
        "A": "The increase in signal strength as it travels",
        "B": "The signal loss (decrease in strength) that occurs as the signal travels over distance",
        "C": "The interference between two separate signals",
        "D": "The process of amplifying a weak signal"
      },
      "correct_answer": "B",
      "explanation": "Attenuation is the loss of signal strength that occurs as a signal travels over distance. It is a key challenge in both wired (copper) and wireless transmission, requiring repeaters or amplifiers for long-distance communication."
    },
    {
      "id": 124,
      "topic": "Modulation",
      "question": "What is Amplitude Modulation (AM)?",
      "options": {
        "A": "A modulation technique that changes the frequency of the carrier wave to encode information",
        "B": "A modulation technique that changes the height (amplitude) of the carrier wave to encode information",
        "C": "A digital modulation technique using binary codes",
        "D": "A technique that changes the phase of the carrier wave"
      },
      "correct_answer": "B",
      "explanation": "Amplitude Modulation (AM) encodes information by changing the height (amplitude) of the carrier wave. The frequency remains constant while the amplitude varies in proportion to the signal being transmitted."
    },
    {
      "id": 125,
      "topic": "Modulation",
      "question": "What is Frequency Modulation (FM)?",
      "options": {
        "A": "A technique that changes the amplitude of the wave to carry information",
        "B": "A technique that encodes information by altering the frequency of the carrier wave",
        "C": "A technique that uses multiple frequencies simultaneously",
        "D": "A digital modulation scheme for fiber optics"
      },
      "correct_answer": "B",
      "explanation": "Frequency Modulation (FM) encodes information by altering the frequency (speed/rate) of the carrier wave, while the amplitude remains constant. FM is more resistant to noise than AM."
    },
    {
      "id": 126,
      "topic": "Multiplexing",
      "question": "What is TDM (Time Division Multiplexing)?",
      "options": {
        "A": "Dividing a channel into multiple frequency bands",
        "B": "Allowing multiple signals to share a channel by allocating each signal specific time slots",
        "C": "Using multiple cables to carry one signal",
        "D": "A technique for encrypting time-sensitive data"
      },
      "correct_answer": "B",
      "explanation": "TDM (Time Division Multiplexing) is a technique where multiple signals share a single communication channel by being allocated specific, non-overlapping time slots. Each signal transmits only during its assigned time slice."
    },
    {
      "id": 127,
      "topic": "Multiplexing",
      "question": "What is FDM (Frequency Division Multiplexing)?",
      "options": {
        "A": "A technique where signals share a channel by being allocated specific time slots",
        "B": "A technique where multiple signals share a medium by being assigned different frequency bands",
        "C": "A technique using multiple physical cables",
        "D": "A digital coding technique for dense data"
      },
      "correct_answer": "B",
      "explanation": "FDM (Frequency Division Multiplexing) allows multiple signals to simultaneously share a single physical medium by assigning each signal a different, non-overlapping frequency band. Radio broadcasting uses this principle."
    },
    {
      "id": 128,
      "topic": "Data Transmission",
      "question": "What is the difference between Synchronous and Asynchronous transmission?",
      "options": {
        "A": "Synchronous is wired; Asynchronous is wireless",
        "B": "Synchronous sends data in a continuous stream timed to a shared clock; Asynchronous sends individual characters with start/stop bits",
        "C": "Synchronous is for voice; Asynchronous is for data",
        "D": "Synchronous is faster; Asynchronous is slower"
      },
      "correct_answer": "B",
      "explanation": "Synchronous transmission sends data in a continuous, timed stream synchronized by a shared clock signal, while Asynchronous transmission sends individual characters preceded by a start bit and followed by stop bit(s), requiring no shared clock."
    },
    {
      "id": 129,
      "topic": "Data Transmission",
      "question": "What is the difference between serial and parallel transmission?",
      "options": {
        "A": "Serial sends multiple bits simultaneously; Parallel sends one bit at a time",
        "B": "Serial sends one bit at a time over a single channel; Parallel sends multiple bits simultaneously over multiple channels",
        "C": "Serial is wireless; Parallel is wired",
        "D": "Serial is for LANs; Parallel is for WANs"
      },
      "correct_answer": "B",
      "explanation": "Serial transmission sends data one bit at a time over a single communication channel, while Parallel transmission sends multiple bits simultaneously over multiple parallel channels, potentially increasing speed but also complexity."
    },
    {
      "id": 130,
      "topic": "Network Topology",
      "question": "What key factors should be considered when choosing a network topology?",
      "options": {
        "A": "Only cost and aesthetics",
        "B": "Required redundancy, traffic pattern, fault tolerance, maintenance ease, and cost of implementation",
        "C": "Only the number of devices to be connected",
        "D": "The geographic location of the network only"
      },
      "correct_answer": "B",
      "explanation": "The document lists required redundancy, traffic pattern, fault tolerance, maintenance ease, and cost of implementation as the main factors considered when choosing a network topology."
    },
    {
      "id": 131,
      "topic": "Definitions and Basic Concepts",
      "question": "What type of topology is typically used in a campus-wide enterprise network with multiple switches connected in a hierarchical structure?",
      "options": {
        "A": "Pure Bus topology",
        "B": "Pure Ring topology",
        "C": "Hybrid topology (e.g., 'star of stars')",
        "D": "Pure Mesh topology"
      },
      "correct_answer": "C",
      "explanation": "A 'star of stars' hybrid topology is a typical configuration for enterprise networks, where multiple nodes connect to switches (star), and those switches are then interconnected in a star-like structure, combining scalability and fault tolerance."
    },
    {
      "id": 132,
      "topic": "ARPANET and Case Studies",
      "question": "What was ARPANET and who sponsored it?",
      "options": {
        "A": "A commercial network sponsored by IBM",
        "B": "A packet-switched network sponsored by the U.S. Department of Defense",
        "C": "A European academic network sponsored by CERN",
        "D": "A telephone network sponsored by AT&T"
      },
      "correct_answer": "B",
      "explanation": "ARPANET was a major packet-switched network sponsored by the U.S. Department of Defense (ARPA). Launched in 1969, it was the direct predecessor of the modern Internet."
    },
    {
      "id": 133,
      "topic": "Data Switching",
      "question": "What is the principle behind packet switching that differentiates it from circuit switching?",
      "options": {
        "A": "Packet switching requires a dedicated line; circuit switching does not",
        "B": "Packet switching splits data into pieces that are routed independently, sharing network resources; circuit switching establishes a dedicated path for the entire duration",
        "C": "Packet switching is only used for voice; circuit switching is only used for data",
        "D": "They are identical in operation"
      },
      "correct_answer": "B",
      "explanation": "Packet switching allows data to be split into many pieces (packets) routed separately and independently through the network, enabling resource sharing. Circuit switching establishes a dedicated, exclusive end-to-end circuit for the entire duration of a communication session."
    },
    {
      "id": 134,
      "topic": "Grid Computing",
      "question": "What type of grid is primarily focused on providing computational capacity for large, parallelizable tasks?",
      "options": {
        "A": "Data Grid",
        "B": "Scavenging Grid",
        "C": "Computational Grid",
        "D": "Storage Grid"
      },
      "correct_answer": "C",
      "explanation": "Computational Grids are primarily designed to provide computational capacity, enabling one to perform 'embarrassingly parallel' tasks—problems that can be easily divided into many independent sub-tasks."
    },
    {
      "id": 135,
      "topic": "Hubs",
      "question": "Why were hubs replaced by switches in modern networks?",
      "options": {
        "A": "Switches are cheaper than hubs",
        "B": "Hubs place all devices in one collision domain, causing collisions and bandwidth sharing that results in poor performance and scalability",
        "C": "Hubs do not support fiber optic cables",
        "D": "Switches support older protocols that hubs don't"
      },
      "correct_answer": "B",
      "explanation": "Hubs were replaced by switches because all devices connected to a hub share the same collision domain and total bandwidth, leading to frequent collisions and poor performance as the network grows. Switches eliminate this problem."
    },
    {
      "id": 136,
      "topic": "Routers",
      "question": "Which routing protocols can a router use? (Select the group that contains protocols mentioned in the document)",
      "options": {
        "A": "HTTP, FTP, SMTP",
        "B": "RIP, OSPF, BGP",
        "C": "TCP, UDP, IP",
        "D": "DNS, DHCP, NAT"
      },
      "correct_answer": "B",
      "explanation": "According to the document, routers can employ routing protocols such as RIP (Routing Information Protocol), OSPF (Open Shortest Path First), and BGP (Border Gateway Protocol) to determine optimal paths for routing IP packets."
    },
    {
      "id": 137,
      "topic": "Gateways",
      "question": "How does a Gateway differ from a Router in terms of function?",
      "options": {
        "A": "Gateways are faster than routers",
        "B": "Routers forward traffic between different networks using the same protocol suite; Gateways manage interoperability between networks using entirely different technologies/protocols",
        "C": "Gateways operate at Layer 3; Routers operate at Layer 7",
        "D": "There is no functional difference; the terms are interchangeable"
      },
      "correct_answer": "B",
      "explanation": "Routers forward traffic between different networks that use the same protocol suite (e.g., IP). Gateways manage interoperability between networks using different technologies and protocols, such as connecting a legacy system to an IP-based network."
    },
    {
      "id": 138,
      "topic": "Network Communication",
      "question": "What role do HTTP and HTTPS play in network communication?",
      "options": {
        "A": "They are routing protocols for guiding packets",
        "B": "They are common application-layer languages allowing computers to communicate at the website level",
        "C": "They are physical layer standards for cable connections",
        "D": "They are transport layer protocols for end-to-end reliability"
      },
      "correct_answer": "B",
      "explanation": "HTTP (HyperText Transfer Protocol) and HTTPS (its secure version) are application-layer protocols that provide a common language allowing computers to communicate with each other at the website level."
    },
    {
      "id": 139,
      "topic": "Modern Network Technologies",
      "question": "What does the transition from IPv4 to IPv6 address?",
      "options": {
        "A": "The need for faster routing algorithms",
        "B": "The lack of available addresses in IPv4 due to the explosive growth of internet-connected devices",
        "C": "The security vulnerabilities in IPv4",
        "D": "The incompatibility of IPv4 with mobile devices"
      },
      "correct_answer": "B",
      "explanation": "The transition from IPv4 to IPv6 was needed due to the exhaustion of IPv4 addresses. With billions of devices connecting to the internet (IoT, smartphones, etc.), the 32-bit IPv4 address space became insufficient."
    },
    {
      "id": 140,
      "topic": "Micro-Computer Networks",
      "question": "What is the primary purpose of Resource Sharing in micro-computer networks?",
      "options": {
        "A": "To increase the processing speed of individual computers",
        "B": "To enable sharing of peripheral devices (printers, scanners) and storage among a group of people",
        "C": "To provide internet access to remote areas",
        "D": "To create backup copies of important data"
      },
      "correct_answer": "B",
      "explanation": "The primary purpose of Resource Sharing in micro-computer networks is to enable sharing of peripheral devices (printers, scanners) and even storage (NAS - Network Attached Storage) among a group of people, reducing costs."
    },
    {
      "id": 141,
      "topic": "Network History",
      "question": "Who sent the first email and what significant syntax did they introduce?",
      "options": {
        "A": "Tim Berners-Lee; he introduced the HTTP protocol",
        "B": "Ray Tomlinson; he introduced the '@-sign' to distinguish usernames from hostnames",
        "C": "Vint Cerf; he introduced the TCP protocol",
        "D": "Leonard Kleinrock; he introduced packet headers"
      },
      "correct_answer": "B",
      "explanation": "In 1971, Ray Tomlinson sent the first email and introduced the '@-sign' convention to separate usernames from hostnames in email addresses, a convention still universally used today."
    },
    {
      "id": 142,
      "topic": "Layered Protocol Design",
      "question": "If an engineer finds that 'ping' works to a destination but a website cannot be loaded, at which layer should they focus their troubleshooting?",
      "options": {
        "A": "Physical Layer (Layer 1)",
        "B": "Network Layer (Layer 3)",
        "C": "Application Layer (Layer 7)",
        "D": "Data Link Layer (Layer 2)"
      },
      "correct_answer": "C",
      "explanation": "If 'ping' works (proving connectivity at Layers 1-3 is functioning), but the website fails to load, the problem is likely at the Application Layer (e.g., a firewall blocking HTTP/HTTPS traffic or a misconfigured web server)."
    },
    {
      "id": 143,
      "topic": "Grid Computing - Architecture",
      "question": "What is the Resource Layer in Grid Computing responsible for?",
      "options": {
        "A": "Hosting user applications",
        "B": "Managing the whole grid as an entity",
        "C": "Protocols for operating a particular node, including information protocols and management protocols (starting/monitoring jobs)",
        "D": "Handling network security for the entire grid"
      },
      "correct_answer": "C",
      "explanation": "The Resource Layer consists of protocols needed to operate a particular node. Information protocols discover available resources (CPU, disk) and management protocols enable actions like starting, monitoring, or cancelling jobs on a remote machine."
    },
    {
      "id": 144,
      "topic": "OSI Model",
      "question": "Which OSI layer manages application sessions, such as those handled by NetBIOS and RPC?",
      "options": {
        "A": "Application Layer",
        "B": "Presentation Layer",
        "C": "Session Layer",
        "D": "Transport Layer"
      },
      "correct_answer": "C",
      "explanation": "The Session Layer (Layer 5) manages application sessions - establishing, maintaining, and terminating sessions between applications. NetBIOS and RPC are examples of Session Layer technologies."
    },
    {
      "id": 145,
      "topic": "LAN Technologies",
      "question": "What are the two main transmission technologies used in Local Area Networks (LANs)?",
      "options": {
        "A": "Satellite and microwave",
        "B": "Ethernet (wired) and Wi-Fi/IEEE 802.11 (wireless)",
        "C": "Coaxial and dial-up",
        "D": "MPLS and BGP"
      },
      "correct_answer": "B",
      "explanation": "LANs use Ethernet (wired, using twisted-pair or fiber-optic cable, often exceeding 1 Gbps) and Wi-Fi (wireless IEEE 802.11) as their two main high-speed transmission technologies."
    },
    {
      "id": 146,
      "topic": "Network Classification",
      "question": "What does WLAN stand for and what standard does it use?",
      "options": {
        "A": "Wide Local Area Network; uses IEEE 802.3",
        "B": "Wireless Local Area Network; uses the Wi-Fi standard to transmit data",
        "C": "Wired LAN Adapter Network; uses Cat8 cabling",
        "D": "Web-Linked Area Node; uses HTTP"
      },
      "correct_answer": "B",
      "explanation": "WLAN stands for Wireless Local Area Network, which uses the Wi-Fi standard (IEEE 802.11) to wirelessly transmit data between nodes."
    },
    {
      "id": 147,
      "topic": "Network Classification",
      "question": "What is a CAN (Campus Area Network)?",
      "options": {
        "A": "A network for content delivery across a country",
        "B": "A network connecting LANs within a specific geographic region such as a university campus or company headquarters",
        "C": "A network specialized for cloud storage access",
        "D": "A consumer-grade home area network"
      },
      "correct_answer": "B",
      "explanation": "A CAN (Campus Area Network) connects multiple LANs within a specific geographic region such as a university campus or a company's headquarters complex, spanning a larger area than a single LAN."
    },
    {
      "id": 148,
      "topic": "Cloud Networking",
      "question": "What is Cloud Networking?",
      "options": {
        "A": "A network that uses cloud-shaped antennas",
        "B": "A specialized WAN in which network resources and services are hosted by a provider in the cloud",
        "C": "A network that connects weather satellites",
        "D": "A type of MAN for metropolitan cloud providers"
      },
      "correct_answer": "B",
      "explanation": "Cloud Networking is a specialized WAN in which network resources and services are hosted by a provider in their cloud infrastructure, accessed by users over the internet."
    },
    {
      "id": 149,
      "topic": "Bridges",
      "question": "What is the relationship between Bridges and modern Switches?",
      "options": {
        "A": "Switches replaced bridges entirely with no functional similarity",
        "B": "Modern switches are essentially multiport bridges; bridges opened the way for the development of switches",
        "C": "Bridges are more advanced than switches",
        "D": "Switches operate at Layer 3 while bridges operated at Layer 2"
      },
      "correct_answer": "B",
      "explanation": "The document states that 'Bridges opened the way for modern switches, which are simply multiport bridges.' A switch is essentially a multi-port bridge that operates at the Data Link Layer (Layer 2)."
    },
    {
      "id": 150,
      "topic": "Guided Media - Fiber Optic",
      "question": "What connectors are used for optical fiber cables?",
      "options": {
        "A": "RJ-45 and BNC connectors",
        "B": "LC, SC, or FC connectors",
        "C": "USB and HDMI connectors",
        "D": "F-type and N-type connectors"
      },
      "correct_answer": "B",
      "explanation": "Optical fiber cables use LC (Lucent Connector), SC (Subscriber Connector), or FC (Ferrule Connector) connectors, which are designed to precisely align the fiber cores for minimal signal loss."
    },
    {
      "id": 151,
      "topic": "Network Transmitters",
      "question": "What technology do advanced Wi-Fi transmitters (Wi-Fi 6/7) use to focus signals toward specific receivers?",
      "options": {
        "A": "Signal repetition",
        "B": "Frequency hopping",
        "C": "Beamforming",
        "D": "MIMO isolation"
      },
      "correct_answer": "C",
      "explanation": "Advanced Wi-Fi 6/7 transmitters use Beamforming, which employs multiple antennas to focus the radio signal toward a specific receiver rather than broadcasting in all directions, increasing range and throughput."
    },
    {
      "id": 152,
      "topic": "Network Transmitters",
      "question": "What is the function of the 'Modulator' component in a network transmitter?",
      "options": {
        "A": "Boosts signal strength",
        "B": "Converts data into timing patterns",
        "C": "Maps digital bits onto physical signal characteristics such as amplitude, frequency, or phase",
        "D": "Removes noise from the incoming signal"
      },
      "correct_answer": "C",
      "explanation": "The Modulator maps digital bits onto physical signal characteristics (amplitude, frequency, or phase) of the carrier signal, enabling digital data to be carried over analog transmission media."
    },
    {
      "id": 153,
      "topic": "Network Transmitters",
      "question": "What is the key limitation of optical transmitters regarding dust?",
      "options": {
        "A": "Dust increases the power consumption",
        "B": "A microscopic speck of dust on the transmitter face can block the signal",
        "C": "Dust causes electrical short circuits in optical transmitters",
        "D": "Dust only affects outdoor optical transmitters"
      },
      "correct_answer": "B",
      "explanation": "Optical transmitters (especially lasers) are extremely sensitive to physical contamination. Even a microscopic speck of dust on the transmitter face can block the optical signal entirely, making cleanliness critical for maintenance."
    },
    {
      "id": 154,
      "topic": "Network History",
      "question": "By the end of 1987, how many computers were connected to the Internet?",
      "options": {
        "A": "Less than 1,000",
        "B": "About 5,000",
        "C": "Exceeded 20,000",
        "D": "More than 1 million"
      },
      "correct_answer": "C",
      "explanation": "According to the document, until the end of 1987, the number of computers connected to the internet exceeded 20,000. Cisco also started producing multi-protocol routers during this period."
    },
    {
      "id": 155,
      "topic": "Internet Architecture",
      "question": "Which two IP versions are currently used for address allocation in the Internet?",
      "options": {
        "A": "IPv2 and IPv3",
        "B": "IPv4 and IPv6",
        "C": "IPv5 and IPv6",
        "D": "IPv4 and IPv5"
      },
      "correct_answer": "B",
      "explanation": "The Internet uses both IPv4 (e.g., 192.168.1.1, 32-bit addresses) and IPv6 (introduced to accommodate the billions of devices now connected to the internet). Routers make packet-forwarding decisions based on these IP addresses."
    },
    {
      "id": 156,
      "topic": "Voice Communication",
      "question": "What technology enabled HD Voice and Spatial Audio in teleconferencing?",
      "options": {
        "A": "POTS combined with AM radio",
        "B": "VoIP with multi-microphone recording and advanced audio codecs creating a 3D audio scene",
        "C": "Traditional circuit-switched telephone networks",
        "D": "Satellite voice communication systems"
      },
      "correct_answer": "B",
      "explanation": "VoIP technology with multi-microphone recording combined with advanced audio codecs made HD Voice and Spatial Audio possible. This recreates a 3D audio scene during teleconferences, making remote participation feel more realistic."
    },
    {
      "id": 157,
      "topic": "Radio Communication",
      "question": "What future development in radio communication is associated with 6G?",
      "options": {
        "A": "A move back to AM and FM frequencies",
        "B": "A transition to terahertz frequencies where the distinction between radio and light waves becomes blurred",
        "C": "The complete replacement of radio with fiber optics",
        "D": "The use of moon-based relay stations"
      },
      "correct_answer": "B",
      "explanation": "6G is associated with a move into terahertz frequencies, where the difference between radio and light waves becomes increasingly blurred. This will enable extremely fast internet speeds beyond those possible with 5G."
    },
    {
      "id": 158,
      "topic": "Digital Communication",
      "question": "What does FEC (Forward Error Correction) enable in digital communication?",
      "options": {
        "A": "It prevents errors from occurring",
        "B": "It allows the receiver to correct corrupted data without needing it to be resent",
        "C": "It forwards error reports to the network administrator",
        "D": "It corrects errors at the source before transmission"
      },
      "correct_answer": "B",
      "explanation": "FEC (Forward Error Correction) is a mathematical algorithm that allows the receiver to detect and correct errors in the received data without requesting a retransmission from the sender, improving efficiency and reliability."
    },
    {
      "id": 159,
      "topic": "Network Communication",
      "question": "According to the document, what additional role do network routers, switches, and access points play in communication?",
      "options": {
        "A": "They generate the data to be transmitted",
        "B": "They guide the information flow through the most optimal route",
        "C": "They encrypt and decrypt all data in transit",
        "D": "They store permanent copies of all transmitted data"
      },
      "correct_answer": "B",
      "explanation": "Routers, switches, and access points are 'Additional Entities' in network communication. Their main role is to guide the information flow through the most optimal route between the source and the destination."
    },
    {
      "id": 160,
      "topic": "Guided Media - Fiber Optic",
      "question": "What encoding techniques allow the latest single-mode fibers to achieve speeds of 800 Gbps to 1.2 Tbps?",
      "options": {
        "A": "AM and FM modulation",
        "B": "PAM4/QAM encoding",
        "C": "8b/10b encoding",
        "D": "NRZ (Non-Return-to-Zero) encoding"
      },
      "correct_answer": "B",
      "explanation": "The latest Single Mode Fibers (SMFs) achieve speeds of 800Gbps to 1.2Tbps using advanced encoding techniques such as PAM4 (Pulse Amplitude Modulation with 4 levels) and QAM (Quadrature Amplitude Modulation)."
    },
    {
      "id": 161,
      "topic": "OSI Model",
      "question": "What is the correct order of OSI layers from lowest to highest?",
      "options": {
        "A": "Physical, Network, Data Link, Transport, Session, Presentation, Application",
        "B": "Physical, Data Link, Network, Transport, Session, Presentation, Application",
        "C": "Application, Presentation, Session, Transport, Network, Data Link, Physical",
        "D": "Data Link, Physical, Network, Transport, Application, Session, Presentation"
      },
      "correct_answer": "B",
      "explanation": "The correct order of OSI layers from lowest (Layer 1) to highest (Layer 7) is: Physical, Data Link, Network, Transport, Session, Presentation, Application. This sequence is often remembered using mnemonics."
    },
    {
      "id": 162,
      "topic": "TCP/IP vs OSI",
      "question": "In the TCP/IP model, which OSI layers are combined into the 'Application Layer'",
      "options": {
        "A": "Layers 1 and 2",
        "B": "Layers 4 and 5",
        "C": "Layers 5, 6, and 7 (Session, Presentation, Application)",
        "D": "Layers 3, 4, and 5"
      },
      "correct_answer": "C",
      "explanation": "In the TCP/IP model, the OSI Session Layer (L5), Presentation Layer (L6), and Application Layer (L7) are all combined into a single 'Application Layer', simplifying the model."
    },
    {
      "id": 163,
      "topic": "TCP/IP vs OSI",
      "question": "In the TCP/IP model, which OSI layers are combined into the 'Network Access Layer'",
      "options": {
        "A": "Layers 3 and 4",
        "B": "Layers 1 and 2 (Physical and Data Link)",
        "C": "Layers 5 and 6",
        "D": "All lower four layers"
      },
      "correct_answer": "B",
      "explanation": "In the TCP/IP model, the OSI Physical Layer (L1) and Data Link Layer (L2) are combined into the 'Network Access Layer' (also called the Link Layer), handling the physical transmission and local addressing."
    },
    {
      "id": 164,
      "topic": "Network Media - Coaxial",
      "question": "What is the physical structure of a coaxial cable?",
      "options": {
        "A": "Two twisted copper wires in a plastic jacket",
        "B": "A center copper conductor wrapped in insulation, surrounded by a conducting metal layer, and a protective jacket",
        "C": "A glass core surrounded by cladding and a protective jacket",
        "D": "Multiple copper wires bundled together in a single sheath"
      },
      "correct_answer": "B",
      "explanation": "A coaxial cable contains a center copper conductor wrapped in an insulation layer, which is then surrounded by a conducting metal layer (braid or foil), and finally covered by a protective outer jacket."
    },
    {
      "id": 165,
      "topic": "Grid Computing",
      "question": "How does gLite middleware differ from the Globus Toolkit?",
      "options": {
        "A": "gLite is used in commercial clouds; Globus Toolkit is academic only",
        "B": "gLite is deployed at CERN while Globus Toolkit is the most widely used general-purpose grid middleware",
        "C": "gLite is faster than Globus Toolkit",
        "D": "They are identical products from different vendors"
      },
      "correct_answer": "B",
      "explanation": "Both gLite and the Globus Toolkit are grid middleware. The Globus Toolkit is the most widely used and general-purpose. gLite is another example of middleware specifically deployed at CERN for the WLCG."
    },
    {
      "id": 166,
      "topic": "Grid Computing - Security",
      "question": "What is 'Delegation' in the context of Grid Computing security?",
      "options": {
        "A": "Assigning administrative rights to a new grid administrator",
        "B": "A service delegating a user's proxy credentials to another service to act on the user's behalf",
        "C": "Restricting code execution in a sandboxed environment",
        "D": "The process of logging in across multiple grid nodes"
      },
      "correct_answer": "B",
      "explanation": "Delegation is a security mechanism where a service (e.g., a job manager) delegates the user's proxy credentials to another service (e.g., a storage service) so that service can act on the user's behalf without exposing the original credentials."
    },
    {
      "id": 167,
      "topic": "Layered Protocol Design",
      "question": "What is 'Modularity' as a benefit of the layered approach in networking?",
      "options": {
        "A": "The ability to add more devices to the network",
        "B": "A protocol in one layer can be replaced independently without affecting the protocols in other layers",
        "C": "The ability to reduce the number of layers for simpler networks",
        "D": "Separating the hardware and software components"
      },
      "correct_answer": "B",
      "explanation": "Modularity means that a protocol in a particular layer can be replaced or upgraded independently of other layers. For example, one can switch from Wi-Fi to Ethernet on the physical level without any change to Application Layer software."
    },
    {
      "id": 168,
      "topic": "Network Communication",
      "question": "What does IP (Internet Protocol) specifically provide in network communication?",
      "options": {
        "A": "End-to-end reliability and packet reordering",
        "B": "Addresses for packets to guide them to the right destination",
        "C": "A common language for web browser communication",
        "D": "Encryption for secure data transfer"
      },
      "correct_answer": "B",
      "explanation": "IP (Internet Protocol) provides addressing for packets to guide them to the right destination. It is a connectionless, best-effort protocol focused on routing, not reliability (which is TCP's responsibility)."
    },
    {
      "id": 169,
      "topic": "Unguided Media - Microwave",
      "question": "What is a major drawback of Terrestrial Microwave communication?",
      "options": {
        "A": "It has very limited bandwidth",
        "B": "It is extremely vulnerable to 'rain fade' and physical obstructions",
        "C": "It requires satellites to function",
        "D": "It can only operate at night"
      },
      "correct_answer": "B",
      "explanation": "Terrestrial Microwave is a line-of-sight technology and is extremely vulnerable to 'rain fade' (signal degradation due to rain) and physical obstructions such as trees and buildings between the antennas."
    },
    {
      "id": 170,
      "topic": "Voice Communication",
      "question": "What is a benefit of voice communication regarding 'Emotional Nuance'?",
      "options": {
        "A": "Voice can be recorded and replayed easily",
        "B": "Voice captures tone, pitch, and inflection, conveying empathy and urgency that text cannot",
        "C": "Voice communication is more secure than text",
        "D": "Voice messages can be translated automatically"
      },
      "correct_answer": "B",
      "explanation": "A key benefit of voice communication is its ability to convey Emotional Nuance. Voice captures tone, pitch, and inflection, which can convey empathy, urgency, sarcasm, and other emotional context that plain text cannot express."
    },
    {
      "id": 171,
      "topic": "Internet Architecture",
      "question": "What role does CDN (Content Delivery Network) play in the Internet architecture?",
      "options": {
        "A": "CDNs provide core routing protocols for the Internet",
        "B": "CDNs are mentioned as a component of Internet architecture for distributing content closer to users",
        "C": "CDNs replace DNS for name resolution",
        "D": "CDNs are exclusively used for satellite communication"
      },
      "correct_answer": "B",
      "explanation": "Content Delivery Networks (CDNs) are listed as a component of Internet architecture, along with edge computing. They distribute cached content geographically closer to end users to improve performance and reduce latency."
    },
    {
      "id": 172,
      "topic": "Networking Principles",
      "question": "According to the document, what are the major network topologies mentioned?",
      "options": {
        "A": "Linear, Circular, and Squared",
        "B": "Star and Mesh",
        "C": "Bus and Ring only",
        "D": "Hub-and-Spoke and Point-to-Point"
      },
      "correct_answer": "B",
      "explanation": "In the 'Network Topology and Transmission Media' principles section, the document specifically states: 'Major network topologies are Star and Mesh.' Other topologies like Bus and Ring are covered in more detail in the Topology topic."
    },
    {
      "id": 173,
      "topic": "Grid Computing",
      "question": "In Grid Computing's business model, how does it differ from Cloud Computing?",
      "options": {
        "A": "Grid is always more expensive than cloud",
        "B": "Grid is often non-profit/academic research; Cloud uses a pay-as-you-go commercial model",
        "C": "Both use the same pay-as-you-go business model",
        "D": "Grid is exclusively for government use; Cloud is for businesses"
      },
      "correct_answer": "B",
      "explanation": "Grid Computing is often used in non-profit/academic research contexts, while Cloud Computing uses a pay-as-you-go commercial model. This reflects their different origins and purposes."
    },
    {
      "id": 174,
      "topic": "Data Encapsulation",
      "question": "What is De-encapsulation?",
      "options": {
        "A": "The process of adding headers to data as it travels down the layers",
        "B": "The reverse of encapsulation; each layer on the receiving end strips off its corresponding header and passes the remaining data upward",
        "C": "The process of compressing data for efficient storage",
        "D": "The process of encrypting data at the source"
      },
      "correct_answer": "B",
      "explanation": "De-encapsulation is the reverse process of encapsulation. On the receiving end, as data travels up the protocol stack, each layer strips off its corresponding header, processes the control information, and passes the remaining data to the next higher layer."
    },
    {
      "id": 175,
      "topic": "MAN Technologies",
      "question": "What does DWDM (Dense Wavelength-Division Multiplexing) do in MAN implementations?",
      "options": {
        "A": "It is a security protocol for MANs",
        "B": "It allows multiple optical signals at different wavelengths to travel simultaneously through the same fiber, greatly increasing capacity",
        "C": "It is a routing protocol specific to metropolitan networks",
        "D": "It is a physical connector type for MAN equipment"
      },
      "correct_answer": "B",
      "explanation": "DWDM (Dense Wavelength-Division Multiplexing) is a technique mentioned for MANs that allows multiple optical signals at different wavelengths (colors of light) to travel simultaneously through the same fiber strand, multiplying the network's capacity."
    },
    {
      "id": 176,
      "topic": "WAN Technologies",
      "question": "What is SD-WAN?",
      "options": {
        "A": "Satellite-Delivered WAN",
        "B": "Software-Defined WAN; a modern approach to managing WAN connections using software-defined principles",
        "C": "Standard-Definition WAN for older networks",
        "D": "Secure Distributed WAN for government networks"
      },
      "correct_answer": "B",
      "explanation": "SD-WAN (Software-Defined WAN) is a modern approach mentioned alongside leased lines, MPLS-based VPNs, and IPsec-based VPNs as a WAN connection type. It applies software-defined networking principles to WAN management."
    },
    {
      "id": 177,
      "topic": "Network Transmitters",
      "question": "What is the advantage of Error Correction Coding (ECC) in modern transmitters?",
      "options": {
        "A": "ECC increases the transmission speed",
        "B": "ECC includes mechanisms to fix data bits that have been flipped (corrupted) by noise",
        "C": "ECC compresses data to save bandwidth",
        "D": "ECC authenticates the transmitting device"
      },
      "correct_answer": "B",
      "explanation": "Error Correction Coding (ECC) is listed as a signal integrity advantage in modern transmitters. It includes mechanisms to fix data bits that have been flipped by electrical noise, improving reliability without retransmission."
    },
    {
      "id": 178,
      "topic": "Network Transmitters",
      "question": "What is a scalability advantage of laser-based fiber transmitters?",
      "options": {
        "A": "They can be easily upgraded to Wi-Fi",
        "B": "Laser-based transmitters can transmit data over 40km-80km without needing a repeater",
        "C": "They automatically adjust power based on distance",
        "D": "They can carry multiple protocols simultaneously"
      },
      "correct_answer": "B",
      "explanation": "A scalability advantage of laser-based fiber transmitters is their ability to transmit data over 40km to 80km without needing signal repeaters, making them ideal for long-haul and metropolitan-area connections."
    },
    {
      "id": 179,
      "topic": "Internet Architecture",
      "question": "What is TLS and what does it ensure in internet communications?",
      "options": {
        "A": "Transport Layer Security; ensures secure, encrypted communication over the internet",
        "B": "Traffic Limiting System; controls bandwidth usage",
        "C": "Time Locked Sequence; ensures ordered packet delivery",
        "D": "Terminal Link Service; manages physical connections"
      },
      "correct_answer": "A",
      "explanation": "TLS (Transport Layer Security) is listed as one of the techniques for ensuring security and privacy in networks. It ensures encrypted, secure communication over the internet, used in HTTPS connections."
    },
    {
      "id": 180,
      "topic": "Digital Communication - Applications",
      "question": "How does Electronic Health Records (EHR) exemplify digital communication?",
      "options": {
        "A": "It allows doctors to print patient records more efficiently",
        "B": "It allows doctors to instantly access a patient's medical history across different hospitals",
        "C": "It monitors patient vital signs using radio waves",
        "D": "It replaces spoken doctor-patient communication"
      },
      "correct_answer": "B",
      "explanation": "EHR (Electronic Health Records) is listed as a real-world application of digital communication. It allows doctors to instantly access a patient's complete medical history across different hospitals, improving healthcare coordination."
    },
    {
      "id": 181,
      "topic": "Radio Communication - Applications",
      "question": "How accurate can GPS positioning be, based on information in the document?",
      "options": {
        "A": "Within 10 meters",
        "B": "Within 1 kilometer",
        "C": "Within centimeters",
        "D": "Within 100 meters"
      },
      "correct_answer": "C",
      "explanation": "The document states that satellites broadcasting GPS radio signals allow a phone to calculate its position 'within centimeters,' illustrating the high precision achievable with modern GPS technology."
    },
    {
      "id": 182,
      "topic": "Radio Communication",
      "question": "What is 'Multipath Distortion' in radio communication?",
      "options": {
        "A": "Using multiple frequencies simultaneously",
        "B": "Signals reflecting off buildings that arrive at the receiver at slightly different times, causing errors",
        "C": "A radio interference pattern from multiple transmitters",
        "D": "The loss of signal strength over distance"
      },
      "correct_answer": "B",
      "explanation": "Multipath Distortion occurs when radio signals reflect off buildings or other surfaces and arrive at the receiver at slightly different times. These multiple signal paths interfere with each other, causing errors in reception."
    },
    {
      "id": 183,
      "topic": "Digital Communication - Challenges",
      "question": "What is 'Data Sovereignty' as a challenge in digital communication?",
      "options": {
        "A": "The technical challenge of protecting data from hackers",
        "B": "Conflicts between countries over where data is stored and who has legal access to it",
        "C": "The challenge of backing up large amounts of digital data",
        "D": "The limited lifespan of digital storage media"
      },
      "correct_answer": "B",
      "explanation": "Data Sovereignty refers to the legal and political conflicts between nations over where digital data is physically stored and which jurisdiction (country) has the legal right to access it, a major challenge in global digital communication."
    },
    {
      "id": 184,
      "topic": "Guided Media - Fiber Optic",
      "question": "What distinguishes Multi Mode Fiber (MMF) from Single Mode Fiber (SMF) in terms of core size and typical use case?",
      "options": {
        "A": "MMF has a 9-micron core for long distances; SMF has a 50/62.5-micron core for short distances",
        "B": "MMF has a thick core (50 or 62.5 microns) using LEDs/VCSELs for under 500m; SMF has a thin ~9-micron core using lasers for over 1km",
        "C": "Both have the same core size; they differ only in coating material",
        "D": "MMF is used outdoors; SMF is used indoors"
      },
      "correct_answer": "B",
      "explanation": "MMF (Multi Mode Fiber) uses a thick core (50 or 62.5 microns) with LEDs or VCSELs, suitable for short distances under 500m in data centers. SMF uses a thin ~9-micron core with lasers for long distances over 1km."
    },
    {
      "id": 185,
      "topic": "Voice Communication",
      "question": "According to the document, what advantage does voice communication have regarding bandwidth?",
      "options": {
        "A": "Voice requires the same bandwidth as video",
        "B": "Compared to video, high-quality voice requires very little data, making it reliable in congested areas",
        "C": "Voice requires no bandwidth at all",
        "D": "Voice requires more bandwidth than text but less than images"
      },
      "correct_answer": "B",
      "explanation": "The document lists 'Low Bandwidth Requirement' as a benefit of voice communication: compared to video, high-quality voice requires very little data, making it reliable even in network-congested areas."
    },
    {
      "id": 186,
      "topic": "Networking Principles",
      "question": "What does 'IPv4' address format look like, according to the document's example?",
      "options": {
        "A": "A 16-digit hexadecimal number",
        "B": "192.168.1.1 (a dotted-decimal notation with 4 octets)",
        "C": "A 12-digit numeric sequence",
        "D": "A combination of letters and numbers like abc.def.ghi"
      },
      "correct_answer": "B",
      "explanation": "The document gives 192.168.1.1 as the standard IPv4 address example, which uses dotted-decimal notation with four octets (four groups of numbers from 0-255 separated by dots)."
    },
    {
      "id": 187,
      "topic": "Grid Computing - Applications",
      "question": "How do banks use Grid Computing according to the document?",
      "options": {
        "A": "For secure customer data storage",
        "B": "For running complex risk assessments and Monte Carlo simulations overnight",
        "C": "For processing online banking transactions in real-time",
        "D": "For training AI models for fraud detection"
      },
      "correct_answer": "B",
      "explanation": "According to the document, banks use internal grids for financial modeling, specifically to run complex risk assessments and Monte Carlo simulations overnight, which require massive parallel computing power."
    },
    {
      "id": 188,
      "topic": "Layered Protocol Design",
      "question": "What is the 'Cross-layer issues' problem in layered protocol design?",
      "options": {
        "A": "Two layers using the same protocol",
        "B": "Lower-layer issues (like signal interference) requiring high-level solutions, but since layers are isolated, passing this information is inefficient",
        "C": "When a layer fails, it affects all other layers simultaneously",
        "D": "Using protocols from one layer in another layer"
      },
      "correct_answer": "B",
      "explanation": "Cross-layer issues occur when a problem at a lower layer (e.g., signal interference at the Physical Layer) requires a solution at a higher layer (e.g., slowing connection via TCP). Because layers are designed to be isolated, passing information between non-adjacent layers is inefficient."
    },
    {
      "id": 189,
      "topic": "WLAN",
      "question": "What is a key disadvantage of Wireless LANs compared to wired Ethernet?",
      "options": {
        "A": "Wireless LANs are always slower in all conditions",
        "B": "Wireless LANs suffer from slightly higher latency and interference compared to wired connections",
        "C": "Wireless LANs cannot support IP addresses",
        "D": "Wireless LANs are more expensive than wired Ethernet"
      },
      "correct_answer": "B",
      "explanation": "While wireless LANs provide convenient connectivity without physical cables, the document notes they 'suffer from slightly higher latency and interference' compared to wired Ethernet connections."
    },
    {
      "id": 190,
      "topic": "Network Classification",
      "question": "What organizational characteristic is typical of Cloud Networking vs. traditional Grid Computing?",
      "options": {
        "A": "Cloud is academic; Grid is commercial",
        "B": "Cloud is centralized with resources virtualized and abstracted from hardware; Grid is decentralized with heterogeneous hardware",
        "C": "Cloud is decentralized; Grid is centralized",
        "D": "Both are equally decentralized"
      },
      "correct_answer": "B",
      "explanation": "Cloud Computing is centralized (provider-owned like AWS/Azure) with virtualized resources abstracted from specific hardware. Grid Computing is decentralized (Virtual Organizations) with heterogeneous hardware resources."
    },
    {
      "id": 191,
      "topic": "IEEE 802 Reference Model",
      "question": "Why does the IEEE 802 standard's separation of LLC and MAC sub-layers create a 'very flexible model of operation'?",
      "options": {
        "A": "It allows any device to connect to any network",
        "B": "Each time a new hardware technology is introduced, the software above (LLC) doesn't need to change to accommodate it",
        "C": "It doubles the network speed",
        "D": "It makes network security easier to implement"
      },
      "correct_answer": "B",
      "explanation": "The separation of LLC and MAC allows for flexibility: when a new technology (e.g., a new Wi-Fi standard) is introduced at the MAC level, the software above (LLC and Network Layer) doesn't need to change, enabling easy technology upgrades."
    },
    {
      "id": 192,
      "topic": "Networking Principles",
      "question": "According to the table in the document, what is the 'Key Component' associated with the 'Reliability' networking principle?",
      "options": {
        "A": "MAC Addresses",
        "B": "Switches & Routers",
        "C": "TCP Acknowledgments",
        "D": "OSI & TCP/IP Models"
      },
      "correct_answer": "C",
      "explanation": "According to the Core Principles table in the document, the 'Reliability' principle (Ensuring data integrity during transit) has 'TCP Acknowledgments' as its Key Component."
    },
    {
      "id": 193,
      "topic": "Networking Principles",
      "question": "According to the Core Principles table, what does the 'Addressing' principle describe?",
      "options": {
        "A": "Adding control info to data at each layer",
        "B": "Moving data across local and wide areas",
        "C": "Uniquely identifying hosts on a network using IP and MAC Addresses",
        "D": "Breaking communication into independent levels"
      },
      "correct_answer": "C",
      "explanation": "According to the Core Principles table, the 'Addressing' principle is described as 'Uniquely identifying hosts on a network,' with the Key Component being 'IP and MAC Addresses'."
    },
    {
      "id": 194,
      "topic": "Networking Principles",
      "question": "What is the Key Component associated with the 'Encapsulation' principle?",
      "options": {
        "A": "OSI & TCP/IP Models",
        "B": "IP and MAC Addresses",
        "C": "Headers & Trailers",
        "D": "TCP Acknowledgments"
      },
      "correct_answer": "C",
      "explanation": "According to the Core Principles table, the 'Encapsulation' principle (Adding control info to data at each layer) uses 'Headers & Trailers' as its Key Component."
    },
    {
      "id": 195,
      "topic": "ARPANET History",
      "question": "What was the first message sent on ARPANET, and what happened during the transmission?",
      "options": {
        "A": "'HELLO', and it was delivered successfully",
        "B": "'LOGIN', but the system failed after the second letter, managing only 'LO'",
        "C": "'TEST', and it was delivered with one-second latency",
        "D": "'PING', which became the basis for the ICMP ping utility"
      },
      "correct_answer": "B",
      "explanation": "The first ARPANET message was 'LOGIN.' The system crashed after successfully transmitting 'LO' (failing at the third letter 'G'). Despite the crash, the test demonstrated that remote networking was possible."
    },
    {
      "id": 196,
      "topic": "Network Classification",
      "question": "What characteristic makes an Intranet 'safe' despite using internet technologies?",
      "options": {
        "A": "Intranets use a completely different protocol from the Internet",
        "B": "Intranets are safe because they are protected by firewalls while using Internet technologies",
        "C": "Intranets have no physical connection to the outside world",
        "D": "Intranet data is always encrypted using military-grade encryption"
      },
      "correct_answer": "B",
      "explanation": "Intranets use Internet technologies but are safe and private due to the presence of firewalls that restrict access from external networks, keeping the network accessible only to authorized internal members."
    },
    {
      "id": 197,
      "topic": "Guided Media - Twisted Pair",
      "question": "Cat8 cable is developed primarily for what environment, and what are its specifications?",
      "options": {
        "A": "Home use; 1 Gbps at 100 MHz over 100 meters",
        "B": "Data Centers; capable of 25-40 Gbps over 30 meters at 2000 MHz",
        "C": "Industrial settings; 10 Gbps at 600 MHz over 90 meters",
        "D": "Campus networks; 100 Gbps at 5000 MHz over 50 meters"
      },
      "correct_answer": "B",
      "explanation": "Cat8 was developed primarily for Data Centers. It is capable of delivering 25 Gbps to 40 Gbps over 30 meters at a frequency of 2000 MHz, supporting the extremely high speeds needed in modern data center environments."
    },
    {
      "id": 198,
      "topic": "Voice Communication",
      "question": "What does PCM's 'compression' benefit refer to in digital voice?",
      "options": {
        "A": "Reducing the file size using lossless algorithms",
        "B": "Stripping out periods of silence in a conversation to conserve bandwidth",
        "C": "Reducing the sampling rate to save processing power",
        "D": "Merging multiple voice streams into one"
      },
      "correct_answer": "B",
      "explanation": "In the context of PCM and digital voice, 'compression' refers to stripping out any periods of silence in a conversation. Since silence contains no useful audio information, removing it conserves bandwidth."
    },
    {
      "id": 199,
      "topic": "Grid Computing",
      "question": "What does it mean that Grid Computing creates a 'virtual supercomputer'?",
      "options": {
        "A": "A simulated computer exists in virtual reality",
        "B": "By harvesting surplus CPU cycles from thousands of distributed machines, the combined power rivals or exceeds that of a physical supercomputer",
        "C": "A cloud instance is configured to mimic supercomputer architecture",
        "D": "Grid software simulates supercomputer operations on ordinary hardware"
      },
      "correct_answer": "B",
      "explanation": "Grid computing creates a 'virtual supercomputer' by harvesting the surplus CPU cycles of thousands of machines around the world. The combined computational power of these distributed resources can match or exceed that of purpose-built supercomputers."
    },
    {
      "id": 200,
      "topic": "Network History - Key Milestones",
      "question": "According to the Key Milestones table, what is the significance of the 1989 WWW Proposal?",
      "options": {
        "A": "It created the TCP/IP protocol suite",
        "B": "It was invented by Tim Berners-Lee to organize information",
        "C": "It introduced the domain name system",
        "D": "It standardized wireless local area networking"
      },
      "correct_answer": "B",
      "explanation": "According to the Key Milestones table, the 1989 WWW Proposal was 'Invented by Tim Berners-Lee to organize info,' providing the foundation for the modern World Wide Web."
    },
    {
      "id": 201,
      "topic": "OSI Model - Application Layer",
      "question": "What is the primary function of the OSI Application Layer?",
      "options": {
        "A": "Physical bit transmission",
        "B": "Packet routing and IP addressing",
        "C": "Providing user interface and network services",
        "D": "Managing physical addressing with MAC"
      },
      "correct_answer": "C",
      "explanation": "The Application Layer (Layer 7) provides the User Interface and Network Services. It is the interface between the network and the user's software applications. Examples include HTTP, FTP, and SMTP."
    },
    {
      "id": 202,
      "topic": "TCP/IP Model",
      "question": "What does the TCP/IP Internet Layer correspond to in the OSI model?",
      "options": {
        "A": "The Transport Layer (Layer 4)",
        "B": "The Network Layer (Layer 3)",
        "C": "The Data Link Layer (Layer 2)",
        "D": "The Session Layer (Layer 5)"
      },
      "correct_answer": "B",
      "explanation": "The TCP/IP Internet Layer corresponds to the OSI Network Layer (Layer 3). It handles routing and path determination, with IP and ICMP as key protocols."
    },
    {
      "id": 203,
      "topic": "Data Encapsulation",
      "question": "What data unit is created at the Network Layer during encapsulation?",
      "options": {
        "A": "Bit",
        "B": "Frame",
        "C": "Segment",
        "D": "Packet"
      },
      "correct_answer": "D",
      "explanation": "At the Network Layer, the Transport Layer segment is placed into a Packet. The Network Layer adds a header containing the source and destination IP addresses."
    },
    {
      "id": 204,
      "topic": "Networking Principles",
      "question": "Which of these is an example of a routing protocol used internally within a network's domain, as mentioned in the document?",
      "options": {
        "A": "BGP",
        "B": "OSPF",
        "C": "HTTP",
        "D": "TCP"
      },
      "correct_answer": "B",
      "explanation": "The document mentions OSPF (Open Shortest Path First) and IS-IS as internal network routing protocols, while BGP is used for inter-domain routing between different autonomous systems."
    },
    {
      "id": 205,
      "topic": "Ring Topology",
      "question": "What is the advantage of a dual-ring configuration in Ring topology?",
      "options": {
        "A": "It doubles the network speed",
        "B": "It provides redundancy, allowing bidirectional transfer and continued operation if one ring fails",
        "C": "It reduces the number of cables needed",
        "D": "It eliminates the need for any network management"
      },
      "correct_answer": "B",
      "explanation": "A dual-ring configuration provides redundancy in Ring topology. If one ring fails, traffic can be rerouted through the second ring. It also allows bidirectional data transfer, addressing the single point of failure weakness of single-ring topology."
    },
    {
      "id": 206,
      "topic": "Routing",
      "question": "How do routers make packet-forwarding decisions?",
      "options": {
        "A": "By using MAC addresses stored in bridging tables",
        "B": "By using sophisticated algorithms with routing tables based on IP addresses",
        "C": "By broadcasting to all ports and letting the destination respond",
        "D": "By following a pre-programmed fixed path for all packets"
      },
      "correct_answer": "B",
      "explanation": "Routers utilize sophisticated algorithms with routing tables to ensure that data is routed optimally from one location to another. Routing decisions are made based on the destination IP address in each packet's header."
    },
    {
      "id": 207,
      "topic": "SAGE System",
      "question": "What was SAGE and what networking milestone did it represent?",
      "options": {
        "A": "The first email system, representing the birth of electronic mail",
        "B": "Semi-Automatic Ground Environment; an early WAN that connected radar sites to command centers in the late 1950s",
        "C": "The first packet-switching network, preceding ARPANET",
        "D": "A European research network, the forerunner of the Internet"
      },
      "correct_answer": "B",
      "explanation": "SAGE (Semi-Automatic Ground Environment) was an early military air defense system that introduced WAN technology in the late 1950s by connecting radar sites to command centers, representing an early forerunner of modern networking."
    },
    {
      "id": 208,
      "topic": "Network Media",
      "question": "According to the document, fiber optic cables are immune to what type of interference?",
      "options": {
        "A": "Solar radiation",
        "B": "Electromagnetic interference (EMI)",
        "C": "Acoustic vibrations",
        "D": "Temperature fluctuations"
      },
      "correct_answer": "B",
      "explanation": "The document states that fiber optic cables are 'immune to electromagnetic interference.' Since data is transmitted as light rather than electrical signals, external electromagnetic fields cannot affect the signal."
    },
    {
      "id": 209,
      "topic": "Voice Communication",
      "question": "What is a 'Privacy Concern' associated with modern voice communication?",
      "options": {
        "A": "Voice calls cannot be encrypted",
        "B": "Voice-activated devices are often 'always listening,' raising significant data privacy issues",
        "C": "Voice recordings can be easily lost",
        "D": "Voice data takes up too much storage space"
      },
      "correct_answer": "B",
      "explanation": "A significant privacy challenge of modern voice communication is that voice-activated devices (like smart speakers) are often in an 'always-listening' mode to detect wake words, which raises serious concerns about continuous audio surveillance and data privacy."
    },
    {
      "id": 210,
      "topic": "Digital Communication - Applications",
      "question": "Which digital communication application enables businesses to run software on remote servers instead of local hardware?",
      "options": {
        "A": "Electronic Health Records",
        "B": "E-Commerce platforms",
        "C": "Cloud Computing (AWS, Azure)",
        "D": "Online Banking"
      },
      "correct_answer": "C",
      "explanation": "Cloud Computing is listed as a real-world application of digital communication that allows businesses to run software on remote servers (AWS, Azure) instead of requiring local hardware, reducing costs and increasing flexibility."
    },
    {
      "id": 211,
      "topic": "Network Classification",
      "question": "What makes P2P (Peer-to-Peer) networks 'highly resilient to failures' yet 'hard to manage'?",
      "options": {
        "A": "P2P networks use dedicated servers that can be easily backed up",
        "B": "Because all nodes are equal with no central authority, there is no single point of failure, but this distributed nature makes centralized management impossible",
        "C": "P2P networks use special fault-tolerant hardware",
        "D": "P2P networks automatically reroute traffic using AI"
      },
      "correct_answer": "B",
      "explanation": "P2P networks are resilient because there's no single point of failure—if one node fails, others continue. However, the same lack of a central authority makes policy enforcement, security management, and content control difficult."
    },
    {
      "id": 212,
      "topic": "Grid Computing",
      "question": "What is a 'Data Grid' specifically designed for?",
      "options": {
        "A": "Providing computing power for simulations",
        "B": "Accessing and managing large amounts of data in one place",
        "C": "Scavenging idle CPU cycles from personal computers",
        "D": "Providing a cloud-based storage service"
      },
      "correct_answer": "B",
      "explanation": "Data Grids are specifically designed to access and manage large amounts of data across distributed locations, providing a unified way to store, find, and retrieve massive datasets spread across different sites."
    },
    {
      "id": 213,
      "topic": "Guided Media",
      "question": "According to the document, what is the primary application of coaxial cable in contemporary networking?",
      "options": {
        "A": "High-speed LAN backbone connections",
        "B": "Cable modem/internet and satellite TV connections (largely phased out of LAN)",
        "C": "Connecting devices in data centers",
        "D": "Long-distance trans-oceanic submarine cables"
      },
      "correct_answer": "B",
      "explanation": "While largely phased out of modern LAN installations, coaxial cable remains crucial for cable modem/internet access (using DOCSIS standards) and satellite TV connections in the 'last mile' to homes."
    },
    {
      "id": 214,
      "topic": "OSI Reference Model",
      "question": "Although the OSI model is rarely used in practice, why is it still widely used by engineers?",
      "options": {
        "A": "Because all modern hardware is designed to the OSI specification",
        "B": "Because it allows isolating a problem to a specific layer during troubleshooting",
        "C": "Because TCP/IP is being replaced by the OSI model",
        "D": "Because OSI is required for government network certifications"
      },
      "correct_answer": "B",
      "explanation": "While TCP/IP is the de facto operational standard, the OSI model is still widely used by engineers as a conceptual troubleshooting framework because it provides a structured way to isolate and identify network problems to a specific layer."
    },
    {
      "id": 215,
      "topic": "Radio Communication",
      "question": "What is the characteristic of Long Wavelength (Low-Frequency) radio waves that makes them unique?",
      "options": {
        "A": "They carry vast amounts of data",
        "B": "They are very long, propagate very far, and can even penetrate seawater",
        "C": "They bounce off the ionosphere",
        "D": "They are used exclusively for local FM radio broadcasts"
      },
      "correct_answer": "B",
      "explanation": "Long Wavelength (Low-Frequency) radio waves are unique because they propagate very far over the Earth and can even penetrate seawater, making them useful for submarine communications and long-range navigation beacons."
    },
    {
      "id": 216,
      "topic": "Digital Communication",
      "question": "What is the 'Infrastructure Cost' challenge of digital communication?",
      "options": {
        "A": "The cost of software licenses",
        "B": "Laying subsea cables and fiber-to-the-home (FTTH) requires multi-billion dollar investments",
        "C": "The ongoing cost of security software",
        "D": "The expense of training network engineers"
      },
      "correct_answer": "B",
      "explanation": "Infrastructure Cost is a major challenge of digital communication. Laying subsea fiber optic cables and extending fiber networks to individual homes (FTTH) requires enormous capital investments, often in the multi-billion dollar range."
    },
    {
      "id": 217,
      "topic": "Network History - 1980s",
      "question": "What was the key development in the late 1980s regarding Cisco?",
      "options": {
        "A": "Cisco invented the World Wide Web",
        "B": "Cisco started producing multi-protocol routers",
        "C": "Cisco deployed the first commercial ISP",
        "D": "Cisco introduced the first wireless networking standard"
      },
      "correct_answer": "B",
      "explanation": "The document notes that by the end of 1987, as the internet exceeded 20,000 connected computers, Cisco also started to produce multi-protocol routers, which were critical for connecting networks using different protocols."
    },
    {
      "id": 218,
      "topic": "Network Communication",
      "question": "What is the correct sequence of the encapsulation process mentioned in the document?",
      "options": {
        "A": "Application → Network → Transport → Data Link → Physical",
        "B": "Application → Transport → Network → Data Link → Physical",
        "C": "Physical → Data Link → Network → Transport → Application",
        "D": "Transport → Application → Network → Data Link → Physical"
      },
      "correct_answer": "B",
      "explanation": "The encapsulation process in the document follows this order: Application Layer generates raw data → Transport Layer creates Segments → Network Layer creates Packets → Data Link Layer creates Frames → Physical Layer converts to Bits."
    },
    {
      "id": 219,
      "topic": "Star Topology",
      "question": "Why do large networks with Star topology require 'high-quality switches'?",
      "options": {
        "A": "To prevent the central device from becoming a bottleneck that causes performance problems",
        "B": "To ensure all cables are the same length",
        "C": "To provide wireless connectivity to all nodes",
        "D": "To enable bidirectional communication"
      },
      "correct_answer": "A",
      "explanation": "In a Star topology, all traffic passes through the central device. In large networks with many nodes, a poor-quality central switch can become a performance bottleneck. High-quality switches with sufficient capacity are required to prevent this."
    },
    {
      "id": 220,
      "topic": "MAN",
      "question": "What is a key challenge of MAN configuration?",
      "options": {
        "A": "MANs can only connect two buildings",
        "B": "Complex routing of data, QoS issues, and needing to agree with service providers on service levels",
        "C": "MANs cannot support fiber optic connections",
        "D": "MANs are too expensive for any practical use"
      },
      "correct_answer": "B",
      "explanation": "The document notes that MAN configuration is complicated because of complex routing, quality of service (QoS) issues, and the necessity to coordinate and agree with service providers on specific service levels."
    },
    {
      "id": 221,
      "topic": "Networking Principles",
      "question": "What is the function of routing tables in routers?",
      "options": {
        "A": "They store the MAC addresses of all devices in the network",
        "B": "They store information about network paths, enabling routers to determine the best route for each packet",
        "C": "They record all data packets transmitted through the router",
        "D": "They manage the router's security policies"
      },
      "correct_answer": "B",
      "explanation": "Routing tables store information about available network paths and their associated metrics. Routers use sophisticated algorithms combined with routing table data to determine the best route for forwarding each incoming packet."
    },
    {
      "id": 222,
      "topic": "Grid vs Cloud",
      "question": "How are computing resources characterized differently in Grid vs. Cloud Computing?",
      "options": {
        "A": "Grid uses virtual machines; Cloud uses physical servers",
        "B": "Grid resources are heterogeneous (diverse hardware); Cloud resources are virtualized and abstracted from hardware",
        "C": "Grid is faster; Cloud is more scalable",
        "D": "Grid is for storage; Cloud is for computation"
      },
      "correct_answer": "B",
      "explanation": "In Grid Computing, resources are heterogeneous—they consist of diverse hardware from different institutions. In Cloud Computing, resources are virtualized and abstracted from the underlying hardware, presenting a uniform interface regardless of the physical machines."
    },
    {
      "id": 223,
      "topic": "IEEE 802 Reference Model",
      "question": "What standard defines the LLC sub-layer?",
      "options": {
        "A": "IEEE 802.3",
        "B": "IEEE 802.11",
        "C": "IEEE 802.2",
        "D": "IEEE 802.1"
      },
      "correct_answer": "C",
      "explanation": "The LLC (Logical Link Control) sub-layer is defined by the IEEE 802.2 standard. It provides the interface to the Network Layer above and handles flow control and error reporting."
    },
    {
      "id": 224,
      "topic": "TCP Protocol",
      "question": "What are the specific mechanisms that TCP uses to ensure reliable delivery?",
      "options": {
        "A": "Only a three-way handshake",
        "B": "Three-way handshake before sending, sequence numbers for packet ordering, and requesting retransmission of missing packets",
        "C": "Sending each packet twice to ensure delivery",
        "D": "Using the fastest available route for all packets"
      },
      "correct_answer": "B",
      "explanation": "TCP ensures reliable delivery through: a three-way handshake before data transfer begins, sequence numbers to arrange packets correctly at the destination, and requesting retransmission of any missing or corrupted packets."
    },
    {
      "id": 225,
      "topic": "OSI Layer Functions",
      "question": "Looking at the OSI/TCP-IP comparison table, which protocol pairs with the TCP/IP 'Internet' layer?",
      "options": {
        "A": "TCP, UDP",
        "B": "HTTP, FTP, SMTP",
        "C": "IP, ICMP",
        "D": "Ethernet, Wi-Fi"
      },
      "correct_answer": "C",
      "explanation": "According to the OSI/TCP-IP comparison table in the document, the TCP/IP Internet Layer corresponds to OSI Layer 3 (Network Layer), and its example protocols are IP and ICMP."
    },
    {
      "id": 226,
      "topic": "Voice Communication",
      "question": "According to the document, what is 'Spatial Audio' in the context of voice communication?",
      "options": {
        "A": "Audio designed to work in outer space",
        "B": "3D audio recreation using multi-microphone recording and advanced codecs that makes remote participants feel physically present",
        "C": "A technique for broadcasting audio to large open spaces",
        "D": "Noise-cancelling technology for microphones"
      },
      "correct_answer": "B",
      "explanation": "Spatial Audio, made possible by VoIP with multi-microphone recording and advanced audio codecs, recreates an audio scene in 3D. This allows teleconference participants to perceive sound from different directions, as if they were physically in the same room."
    },
    {
      "id": 227,
      "topic": "Network History",
      "question": "What event in 1995 marked the full commercialization of the Internet?",
      "options": {
        "A": "The launch of the first commercial ISP",
        "B": "The retirement of NSFNET, when the academic backbone became the fully commercial Internet",
        "C": "The introduction of the first commercial browser",
        "D": "The adoption of TCP/IP by all major corporations"
      },
      "correct_answer": "B",
      "explanation": "In 1995, NSFNET (the National Science Foundation Network, which served as the academic backbone of the internet) was retired. This transition handed the Internet fully over to commercial providers, marking its complete commercialization."
    },
    {
      "id": 228,
      "topic": "Networking Principles",
      "question": "According to the document, what is the function of the 'Filter' component in a network transmitter?",
      "options": {
        "A": "It blocks unauthorized network traffic",
        "B": "It removes unwanted noise and ensures the signal stays within its assigned frequency/spectrum",
        "C": "It converts analog signals to digital",
        "D": "It manages authentication for the transmitting device"
      },
      "correct_answer": "B",
      "explanation": "The Filter component in a network transmitter removes unwanted noise from the signal and ensures it stays within its assigned frequency or spectrum, preventing interference with adjacent channels."
    },
    {
      "id": 229,
      "topic": "Grid Computing",
      "question": "What key security challenge does Grid Computing face, as illustrated in the document?",
      "options": {
        "A": "Physical security of computing resources",
        "B": "A researcher needing to perform computation on another institution's supercomputer without being given full, unrestricted access to all its resources",
        "C": "The cost of implementing encryption across all nodes",
        "D": "The lack of security standards for grid computing"
      },
      "correct_answer": "B",
      "explanation": "The document illustrates the core security challenge: a researcher at University A needs to use a supercomputer at University B but University B cannot give them full, unrestricted access. The solutions (SSO, Delegation, Sandboxing) address this need for 'controlled sharing'."
    },
    {
      "id": 230,
      "topic": "Network Topology",
      "question": "What does the 'hierarchical approach' in real-world networks involve?",
      "options": {
        "A": "Having one supercomputer at the top managing all other devices",
        "B": "Organizing the network into layers such as access, distribution, and core, effectively combining star and mesh properties",
        "C": "Ordering all devices by their MAC addresses",
        "D": "Prioritizing traffic from management devices over user devices"
      },
      "correct_answer": "B",
      "explanation": "The hierarchical approach organizes a network into defined layers (access, distribution, core), effectively combining different topology types. Star topologies are often used at lower levels while mesh properties are used at the core for redundancy."
    },
    {
      "id": 231,
      "topic": "Radio Communication",
      "question": "What is 'Battery Drain' as a challenge in radio communication?",
      "options": {
        "A": "Radio signals deplete the batteries in nearby electronic devices",
        "B": "High-speed radio communication (like 5G/6G) requires significant power from mobile devices",
        "C": "Radio towers require frequent battery replacements",
        "D": "Radio interference causes batteries to discharge faster"
      },
      "correct_answer": "B",
      "explanation": "Battery Drain is listed as a challenge because the high-speed radio communication circuits required for technologies like 5G and 6G are power-intensive, significantly consuming the battery life of mobile devices."
    },
    {
      "id": 232,
      "topic": "Layered Protocol Design",
      "question": "In the TCP/IP model, what is the primary concern of the Transport Layer?",
      "options": {
        "A": "Routing packets between networks",
        "B": "Physical placement of data on wires",
        "C": "Ensuring data reaches the right application (host-to-host communication)",
        "D": "Providing a user interface for applications"
      },
      "correct_answer": "C",
      "explanation": "The Transport Layer's primary concern is 'host-to-host' communication—making sure the data reaches the correct application (process) running on the destination device, using port numbers to identify the target application."
    },
    {
      "id": 233,
      "topic": "Digital Communication",
      "question": "What does 'Technological Obsolescence' mean as a challenge in digital communication?",
      "options": {
        "A": "Old protocols become incompatible with new networks",
        "B": "Hardware becomes outdated quickly, requiring constant upgrades to stay compatible with new standards",
        "C": "Digital skills become obsolete as AI takes over",
        "D": "Digital encryption becomes weaker over time"
      },
      "correct_answer": "B",
      "explanation": "Technological Obsolescence refers to the rapid pace of advancement in digital communication technology. Hardware devices become outdated quickly, requiring organizations to constantly invest in upgrades to stay compatible with new standards."
    },
    {
      "id": 234,
      "topic": "Radio Communication",
      "question": "Which type of radio wave is used for Air Traffic Control communications?",
      "options": {
        "A": "Long Wavelength Low-Frequency waves",
        "B": "Ultra High Frequency (UHF/SHF) and Very High Frequency (VHF) dedicated bands",
        "C": "Terahertz waves for 6G",
        "D": "High Frequency (HF) for ionospheric bouncing"
      },
      "correct_answer": "B",
      "explanation": "Air Traffic Control is listed as a real-world application of radio communication where pilots and controllers use dedicated radio bands to safely guide thousands of flights daily. ATC typically uses VHF and UHF bands."
    },
    {
      "id": 235,
      "topic": "Network Communication",
      "question": "What does TCP ensure when information is lost during network communication?",
      "options": {
        "A": "It deletes the incomplete data and requests a complete resend of the entire file",
        "B": "It ensures the missing piece will be resent",
        "C": "It notifies the user that data was lost",
        "D": "It attempts to reconstruct the lost data from adjacent packets"
      },
      "correct_answer": "B",
      "explanation": "TCP (Transmission Control Protocol) provides reliability by ensuring that if any information is lost during transmission, the missing piece will be requested and resent from the sender."
    },
    {
      "id": 236,
      "topic": "Grid Computing Architecture",
      "question": "What example of a management protocol is given for the Resource Layer in Grid Computing?",
      "options": {
        "A": "TCP/IP",
        "B": "Grid Security Infrastructure (GSI)",
        "C": "Grid Resource Allocation Manager (GRAM)",
        "D": "gLite"
      },
      "correct_answer": "C",
      "explanation": "The document gives GRAM (Grid Resource Allocation Manager) as an example of a management protocol in the Resource Layer, enabling actions like starting a job on a remote machine, monitoring its execution, or cancelling it."
    },
    {
      "id": 237,
      "topic": "Networking Principles",
      "question": "In the context of LAN vs. WAN priorities, what do LANs prioritize?",
      "options": {
        "A": "Wide geographic coverage and resilience",
        "B": "Speed and low latency",
        "C": "Cost reduction and public accessibility",
        "D": "Multi-protocol support and inter-domain routing"
      },
      "correct_answer": "B",
      "explanation": "The document explicitly states that 'LANs prioritize speed and low latency.' This is contrasted with WANs, which sacrifice latency for geographic coverage and must manage multiple administrative domains."
    },
    {
      "id": 238,
      "topic": "Voice Communication",
      "question": "What is 'Transcription Accuracy' as a challenge in voice communication?",
      "options": {
        "A": "The difficulty of converting written text to speech",
        "B": "Converting voice-to-text for records still struggles with heavy accents or technical jargon",
        "C": "The time it takes to manually transcribe audio recordings",
        "D": "The storage space needed for voice transcripts"
      },
      "correct_answer": "B",
      "explanation": "Transcription Accuracy is listed as a challenge because current automated voice-to-text (Speech-to-Text) systems still have difficulty accurately transcribing speech with heavy accents, regional dialects, or technical terminology."
    },
    {
      "id": 239,
      "topic": "Network Communication",
      "question": "What is the role of fiber optic cables in guided media, according to the document?",
      "options": {
        "A": "They transmit electrical current at high voltage",
        "B": "They transmit data in the form of light at high speed",
        "C": "They are used exclusively for television broadcasting",
        "D": "They carry both power and data simultaneously"
      },
      "correct_answer": "B",
      "explanation": "The document describes fiber optic cables as transmitting data in the form of light (as opposed to electricity in copper wires), which enables very high speeds and immunity to electromagnetic interference."
    },
    {
      "id": 240,
      "topic": "OSI Reference Model",
      "question": "According to the document, which OSI layers are responsible for 'actual transport of information throughout the network'?",
      "options": {
        "A": "Layers L7-L5 (Upper Layers)",
        "B": "Layer L4 (Transport Layer) alone",
        "C": "Lower Layers L3, L2, L1 using routing, hardware addressing, and electrical signaling",
        "D": "All seven layers equally"
      },
      "correct_answer": "C",
      "explanation": "The document states that 'Lower Layers', L3, L2, L1, are responsible for the actual transport of the information throughout the network using routing (L3), hardware addressing (L2), and electrical signaling (L1)."
    },
    {
      "id": 241,
      "topic": "Digital Communication",
      "question": "What does the 'Searchability' advantage of digital communication mean?",
      "options": {
        "A": "It is easy to find missing data packets",
        "B": "Digital data is indexed and searchable, allowing near-instant retrieval of information from massive databases",
        "C": "Users can search for any website using keywords",
        "D": "Network engineers can search for faults automatically"
      },
      "correct_answer": "B",
      "explanation": "Searchability is a major advantage of digital communication: digital data can be indexed and made searchable, enabling near-instant retrieval of specific information from massive databases, something impossible with analog records."
    },
    {
      "id": 242,
      "topic": "Radio Communication",
      "question": "What is 'Rapid Deployment' as an advantage of radio communication?",
      "options": {
        "A": "Radio signals can be sent instantly",
        "B": "Wireless networks can be set up much faster than digging trenches for physical cables",
        "C": "Radio equipment can be updated remotely",
        "D": "Radio frequencies can be allocated quickly by governments"
      },
      "correct_answer": "B",
      "explanation": "Rapid Deployment is listed as an advantage: wireless (radio) networks can be set up significantly faster than wired networks because they don't require the time-consuming process of laying physical cables in trenches."
    },
    {
      "id": 243,
      "topic": "Voice Communication - Benefits",
      "question": "What does 'Low Cognitive Load' mean as a benefit of voice communication?",
      "options": {
        "A": "Voice communication requires less processing power",
        "B": "Speaking and listening are natural human functions, making voice more accessible than typing for many users",
        "C": "Voice messages require less memory to store",
        "D": "Voice systems are simpler to build than text systems"
      },
      "correct_answer": "B",
      "explanation": "Low Cognitive Load refers to the fact that speaking and listening are fundamental, natural human cognitive functions. This makes voice communication more intuitively accessible and less mentally taxing than composing written text for many people."
    },
    {
      "id": 244,
      "topic": "Network Transmitters - Wireless",
      "question": "What modulation technique do wireless transmitters use to encode data onto a carrier wave?",
      "options": {
        "A": "PCM (Pulse-Code Modulation)",
        "B": "QAM (Quadrature Amplitude Modulation) or OFDM (Orthogonal Frequency Division Multiplexing)",
        "C": "8b/10b line coding",
        "D": "NRZ (Non-Return-to-Zero) signaling"
      },
      "correct_answer": "B",
      "explanation": "Wireless transmitters use modulation techniques like QAM (Quadrature Amplitude Modulation) or OFDM (Orthogonal Frequency Division Multiplexing) to 'hitch' digital data onto a radio frequency carrier wave."
    },
    {
      "id": 245,
      "topic": "Network History",
      "question": "What does the '@' sign in email addresses represent, as introduced by Ray Tomlinson?",
      "options": {
        "A": "It marks the beginning of an email address",
        "B": "It distinguishes the username from the hostname (server) in an email address",
        "C": "It stands for 'address' in email notation",
        "D": "It separates the local domain from the global domain"
      },
      "correct_answer": "B",
      "explanation": "Ray Tomlinson introduced the '@-sign' in email addresses to distinguish the username (person) from the hostname (the server/computer where the mail account resides), creating the standard username@hostname format."
    },
    {
      "id": 246,
      "topic": "Network Media",
      "question": "What is the key advantage of fiber optics over copper cables regarding distance?",
      "options": {
        "A": "Fiber can only be used in indoor environments",
        "B": "Fiber supports much higher speeds and much longer distances, making it immune to electromagnetic interference",
        "C": "Fiber is cheaper to install than copper",
        "D": "Fiber carries both power and data"
      },
      "correct_answer": "B",
      "explanation": "The document highlights that fiber optic cables support much higher speeds and much longer distances than copper cables, and are also immune to electromagnetic interference—three key advantages."
    },
    {
      "id": 247,
      "topic": "WAN",
      "question": "What makes WAN performance 'less consistent' compared to LAN?",
      "options": {
        "A": "WANs use older protocols",
        "B": "Higher latency and unpredictable conditions due to long-distance links and multiple administrative domains being involved",
        "C": "WAN equipment is less reliable than LAN equipment",
        "D": "WANs can only be used during business hours"
      },
      "correct_answer": "B",
      "explanation": "WANs have higher latency and less consistent performance compared to LANs because of the unpredictable conditions over long-distance links and the involvement of multiple administrative domains, each with their own policies and potential issues."
    },
    {
      "id": 248,
      "topic": "Grid Computing - Architecture",
      "question": "In the Hourglass Model, what is the purpose of the 'narrow waist' concept?",
      "options": {
        "A": "To reduce the bandwidth used by the grid",
        "B": "To define only the essential protocols needed for communication, abstracting away implementation details below and supporting diverse applications above",
        "C": "To limit the number of users who can access the grid",
        "D": "To physically reduce the number of cables in the grid"
      },
      "correct_answer": "B",
      "explanation": "In the Hourglass Model, the 'narrow waist' represents the essential protocols layer that connects the diverse lower-level hardware (fabric) to the wide range of upper-level applications. By keeping this interface minimal, the architecture achieves flexibility and interoperability."
    },
    {
      "id": 249,
      "topic": "Radio - Broadcasting",
      "question": "What is the 'Broadcasting Capability' advantage of radio communication?",
      "options": {
        "A": "Radio stations can broadcast weather updates automatically",
        "B": "A single transmitter can reach millions of receivers simultaneously",
        "C": "Radio signals can be recorded and re-broadcast",
        "D": "Radios can receive signals from multiple transmitters simultaneously"
      },
      "correct_answer": "B",
      "explanation": "Broadcasting Capability is a major advantage of radio: a single transmitter can reach an unlimited number of receivers simultaneously (like a satellite radio broadcast to millions of car radios), which is impossible with point-to-point wired connections."
    },
    {
      "id": 250,
      "topic": "Digital Communication",
      "question": "How does digital encryption provide 'End-to-End' security?",
      "options": {
        "A": "Encryption at each router along the path",
        "B": "Data is encrypted at the source and only decrypted at the final destination, making it nearly impossible for unauthorized parties to read",
        "C": "Encryption only at the physical layer",
        "D": "Using government-mandated encryption keys"
      },
      "correct_answer": "B",
      "explanation": "End-to-End encryption means data is encrypted at its source and only decrypted at the intended final destination. No intermediate nodes (routers, ISPs) can read the content, providing strong security against interception."
    },
    {
      "id": 251,
      "topic": "OSI Model - Data Link",
      "question": "According to the document, what examples of protocols operate at the OSI Data Link Layer?",
      "options": {
        "A": "HTTP, FTP, SMTP",
        "B": "TCP, UDP",
        "C": "Ethernet and MAC addresses",
        "D": "IP and ICMP"
      },
      "correct_answer": "C",
      "explanation": "The document specifies that the Data Link Layer facilitates data transmission with error correction 'e.g., Ethernet, MAC addresses.' Ethernet is a Data Link Layer protocol, and MAC addressing is a Data Link Layer function."
    },
    {
      "id": 252,
      "topic": "TCP/IP Model - Transport",
      "question": "What does the document say TCP does when a network becomes congested?",
      "options": {
        "A": "TCP drops all low-priority packets",
        "B": "TCP disconnects and waits for the congestion to clear",
        "C": "TCP slows down the traffic (manages flow control) when the network is congested",
        "D": "TCP switches to a faster route"
      },
      "correct_answer": "C",
      "explanation": "The document specifically states that TCP 'manages the flow (e.g., when the network is congested, it slows down the traffic).' This congestion control mechanism prevents network collapse by reducing transmission rates when the network is overloaded."
    },
    {
      "id": 253,
      "topic": "Network History",
      "question": "What does the lifting of restrictions from commercial use of the Internet in the 1990s signify?",
      "options": {
        "A": "It was a minor technical change",
        "B": "It opened the internet to businesses and entrepreneurs, leading to the commercialization and explosion of e-commerce and consumer internet services",
        "C": "It only affected government networks",
        "D": "It reduced the security of the internet"
      },
      "correct_answer": "B",
      "explanation": "The lifting of restrictions on commercial use of the Internet in the early 1990s was a transformative event. It opened the Internet to businesses, entrepreneurs, and the general public, triggering explosive growth in e-commerce and consumer internet services."
    },
    {
      "id": 254,
      "topic": "Voice Communication",
      "question": "What is 'Real-Time Feedback' as a benefit of voice communication?",
      "options": {
        "A": "Voice systems can provide instant automated responses",
        "B": "Voice allows for immediate clarification and 'active listening,' reducing the risk of misunderstood instructions",
        "C": "Voice communication provides real-time transcription feedback",
        "D": "Voice quality feedback is provided to the speaker in real-time"
      },
      "correct_answer": "B",
      "explanation": "Real-Time Feedback is the ability in voice communication to immediately clarify points, ask questions, and practice 'active listening.' This immediate back-and-forth reduces miscommunication compared to asynchronous text messages."
    },
    {
      "id": 255,
      "topic": "Grid Computing",
      "question": "The Grid Security Infrastructure (GSI) is in which architectural layer of Grid Computing?",
      "options": {
        "A": "Fabric Layer",
        "B": "Connectivity Layer",
        "C": "Resource Layer",
        "D": "Application Layer"
      },
      "correct_answer": "B",
      "explanation": "GSI (Grid Security Infrastructure) is in the Connectivity Layer of the Hourglass Model. This layer deals with communication and security issues, and GSI provides the authentication mechanism for secure cross-institutional access."
    },
    {
      "id": 256,
      "topic": "Network Classification",
      "question": "Client-Server architecture is described as having 'great potential for growth, though being quite inflexible.' What causes this inflexibility?",
      "options": {
        "A": "Client-Server networks use old, outdated hardware",
        "B": "The centralized nature of Client-Server architecture creates a dependency on the central servers",
        "C": "Client-Server networks cannot be expanded",
        "D": "Client devices cannot be upgraded independently"
      },
      "correct_answer": "B",
      "explanation": "The inflexibility of Client-Server architecture stems from its centralized nature. All clients depend on the central servers for services. Any changes to the central infrastructure can affect all clients, and the system requires significant central management."
    },
    {
      "id": 257,
      "topic": "LAN Technologies",
      "question": "What does WAN use for long-distance data transfer that LAN does not typically require?",
      "options": {
        "A": "Ethernet switches",
        "B": "Fiber-optics, leased copper, satellite communications, and microwave links",
        "C": "Wireless Wi-Fi access points",
        "D": "Local switches and hubs"
      },
      "correct_answer": "B",
      "explanation": "WAN uses long-distance transmission technologies including fiber-optics, leased copper lines, satellite communications, and microwave links to span geographical distances that far exceed the reach of typical LAN technologies."
    },
    {
      "id": 258,
      "topic": "Network Transmitters",
      "question": "What is 'Differential Signaling' used for in copper Ethernet transmitters?",
      "options": {
        "A": "To create different voltage levels for 0s and 1s",
        "B": "To carry the original signal on one wire and the inverted signal on the other, so noise (which affects both equally) cancels out, reducing EMI",
        "C": "To separate multiple data streams on a single cable",
        "D": "To convert analog signals to digital"
      },
      "correct_answer": "B",
      "explanation": "Differential signaling uses two wires: one carries the original signal and the other carries the inverted signal. Any electromagnetic noise that is induced (being common to both wires) cancels out at the receiver, significantly reducing EMI."
    },
    {
      "id": 259,
      "topic": "Micro-Computer Networks",
      "question": "What is 'Distributed Processing' in micro-computer networks, and how does it differ from mainframe computing?",
      "options": {
        "A": "It is the same as mainframe computing with extra steps",
        "B": "Distributed processing allocates computational work among several individual computers, contrasting with mainframes which use one big machine for all processes",
        "C": "It distributes data storage but uses a central processor",
        "D": "It sends processing tasks to a cloud server"
      },
      "correct_answer": "B",
      "explanation": "Distributed Processing in micro-computer networks means that instead of one powerful mainframe doing all computation, the work is distributed across many individual computers. Each computer handles part of the workload, creating a more flexible and resilient system."
    },
    {
      "id": 260,
      "topic": "Network History",
      "question": "What was significant about the SAGE (Semi-Automatic Ground Environment) system in terms of networking history?",
      "options": {
        "A": "It was the first packet-switching network",
        "B": "It introduced early WAN technology in the late 1950s by connecting radar sites to command centers",
        "C": "It was the first use of TCP/IP",
        "D": "It was the first commercial internet provider"
      },
      "correct_answer": "B",
      "explanation": "SAGE introduced early WAN (Wide Area Network) technology in the late 1950s, connecting radar sites to command centers. This was one of the earliest examples of geographically distributed networked computing, predating ARPANET."
    },
    {
      "id": 261,
      "topic": "Guided Media",
      "question": "What is the primary advantage of copper twisted-pair cable that makes it the most common LAN cable?",
      "options": {
        "A": "It provides the highest speeds of any cable type",
        "B": "It is the most affordable option for short to moderate distances inside buildings",
        "C": "It is completely immune to electromagnetic interference",
        "D": "It can carry data over 100km without amplification"
      },
      "correct_answer": "B",
      "explanation": "Copper twisted-pair cable is described as 'the most common, affordable option for short to moderate distances inside buildings.' Its combination of low cost, flexibility, and adequate performance makes it dominant in LAN installations."
    },
    {
      "id": 262,
      "topic": "Radio Communication",
      "question": "What is 'Non-Line-of-Sight (NLOS)' as an advantage of advanced radio communication?",
      "options": {
        "A": "Radio waves can be seen by the naked eye",
        "B": "Advanced radio like 5G can 'bounce' signals off buildings to reach users without a direct view of the tower",
        "C": "Radio towers can be placed underground",
        "D": "Radio signals travel faster than light"
      },
      "correct_answer": "B",
      "explanation": "NLOS (Non-Line-of-Sight) capability means that advanced radio technologies like 5G can reach users even when there is no direct, unobstructed path between the antenna and the receiver, by reflecting signals off surfaces like buildings."
    },
    {
      "id": 263,
      "topic": "Voice Communication",
      "question": "What does the document say about 'Acoustic Noise' as a challenge in voice communication?",
      "options": {
        "A": "Acoustic noise only affects digital voice, not analog",
        "B": "Background interference such as wind, traffic, or office chatter can degrade signal quality",
        "C": "Acoustic noise is amplified by VoIP technology",
        "D": "Acoustic noise can be completely eliminated by modern codecs"
      },
      "correct_answer": "B",
      "explanation": "The document lists Acoustic Noise as a challenge: background interference (wind, traffic, or office chatter) can degrade the signal quality of voice communication, making it harder for the recipient to understand the speaker."
    },
    {
      "id": 264,
      "topic": "Network Transmitters",
      "question": "What does the 'Amplifier' component do in a network transmitter?",
      "options": {
        "A": "It encodes data into a specific pattern",
        "B": "It boosts the signal strength to ensure it can reach the destination despite medium resistance",
        "C": "It modulates data onto a carrier frequency",
        "D": "It filters out electromagnetic interference"
      },
      "correct_answer": "B",
      "explanation": "The Amplifier in a network transmitter boosts the signal strength to overcome the resistance and signal loss (attenuation) inherent in any transmission medium, ensuring the signal can reach its intended destination."
    },
    {
      "id": 265,
      "topic": "Internet Architecture",
      "question": "What is 'anycast routing' mentioned in the Internet architecture section?",
      "options": {
        "A": "Routing that sends packets to all possible destinations",
        "B": "A routing technique where a packet is delivered to the nearest node in a group of potential receivers with the same address",
        "C": "Routing that randomly selects paths for load balancing",
        "D": "A type of multicast routing for specific groups"
      },
      "correct_answer": "B",
      "explanation": "Anycast routing is mentioned as a further development in Internet architecture. It routes packets to the topologically nearest (or best-positioned) node in a group of nodes sharing the same IP address, used in CDNs and DNS for performance."
    },
    {
      "id": 266,
      "topic": "Grid Computing - Applications",
      "question": "What does Folding@home specifically simulate to aid disease research?",
      "options": {
        "A": "DNA replication processes",
        "B": "Protein folding, to aid research on diseases like Alzheimer's and COVID-19",
        "C": "Cellular division in cancer cells",
        "D": "Brain neural pathway mapping"
      },
      "correct_answer": "B",
      "explanation": "Folding@home is a distributed computing project that uses grid computing power to simulate protein folding—the process by which proteins assume their functional 3D shapes. Understanding misfolding helps research diseases like Alzheimer's and COVID-19."
    },
    {
      "id": 267,
      "topic": "Voice Communication",
      "question": "What is 'Hands-Free Interaction' as a benefit of voice communication?",
      "options": {
        "A": "Voice calls that don't require holding a phone",
        "B": "Enables safe communication while driving or performing manual labor through voice-activated systems",
        "C": "Wireless headsets that eliminate holding equipment",
        "D": "Automated systems that answer calls without human involvement"
      },
      "correct_answer": "B",
      "explanation": "Hands-Free Interaction is the ability to communicate verbally without using hands, which enables safe communication while driving or performing manual tasks through voice-activated systems, preventing accidents and enabling multitasking."
    },
    {
      "id": 268,
      "topic": "Networking Principles",
      "question": "What does the document mean by 'Addressing' principle's 'Uniquely identifying hosts'?",
      "options": {
        "A": "Each host is given a name in the network management database",
        "B": "Every device on a network is assigned unique identifiers (IP for logical addressing, MAC for physical) so data can be sent to the correct destination",
        "C": "Hosts identify themselves using usernames",
        "D": "A directory service assigns names to hosts"
      },
      "correct_answer": "B",
      "explanation": "The Addressing principle ensures that every device (host) on a network has a unique identifier. IP addresses provide logical addressing for routing across networks, while MAC addresses provide physical addressing for local network delivery."
    },
    {
      "id": 269,
      "topic": "Digital Communication",
      "question": "What is 'Scalability' as a benefit of digital communication, according to the document?",
      "options": {
        "A": "Digital networks can scale to accommodate any number of users",
        "B": "Modern fiber backbones can be upgraded to Terabit speeds by simply changing the hardware at the ends of the cable",
        "C": "Digital protocols can scale to any bandwidth requirement",
        "D": "Digital storage can be scaled infinitely in the cloud"
      },
      "correct_answer": "B",
      "explanation": "The document's 'Scalability' benefit for digital communication specifically refers to fiber optic infrastructure: modern fiber backbones can be upgraded to Terabit speeds simply by upgrading the transmitter/receiver hardware at each end, without replacing the cable itself."
    },
    {
      "id": 270,
      "topic": "Bus Topology",
      "question": "Why is Bus topology described as having 'relatively low installation costs'?",
      "options": {
        "A": "It requires no switches or hubs",
        "B": "It uses a single shared cable for all nodes, reducing material costs",
        "C": "It is a wireless topology with no cable costs",
        "D": "It uses inexpensive coaxial connectors"
      },
      "correct_answer": "B",
      "explanation": "Bus topology has relatively low installation costs because all nodes connect to and share a single communication medium (the 'bus' cable). This eliminates the need for a central switching device and reduces the total amount of cabling required."
    },
    {
      "id": 271,
      "topic": "MAN",
      "question": "What cost advantage does a MAN offer to organizations with multiple campuses in the same city?",
      "options": {
        "A": "MANs are always free to use",
        "B": "Several LANs can be combined within a powerful network instead of relying solely on expensive WAN links",
        "C": "MANs eliminate the need for internet connectivity",
        "D": "MANs reduce the cost of individual devices"
      },
      "correct_answer": "B",
      "explanation": "A MAN provides cost-effectiveness by combining several local LANs within a single, high-performance metropolitan network. This can be more economical than paying for expensive WAN (long-distance) links between each campus location."
    },
    {
      "id": 272,
      "topic": "Network Communication",
      "question": "What are the two main types of entities involved in every network communication interaction?",
      "options": {
        "A": "Servers and databases",
        "B": "Source (Sender) and Destination (Receiver)",
        "C": "Routers and switches",
        "D": "Clients and firewalls"
      },
      "correct_answer": "B",
      "explanation": "Every network communication interaction involves at least two core entities: the Source (the Sender, which generates the data stream) and the Destination (the Receiver, which processes the received data)."
    },
    {
      "id": 273,
      "topic": "Networking Principles",
      "question": "What does the document say is the function of 'Switches & Routers' according to the Core Principles table?",
      "options": {
        "A": "Uniquely identifying hosts on a network",
        "B": "Moving data across local and wide areas (Switching/Routing principle)",
        "C": "Ensuring data integrity during transit",
        "D": "Breaking communication into independent levels"
      },
      "correct_answer": "B",
      "explanation": "According to the Core Principles table, Switches & Routers are the Key Components for the 'Switching/Routing' principle, which is described as 'Moving data across local and wide areas'."
    },
    {
      "id": 274,
      "topic": "Internet Architecture",
      "question": "What does IPSec do in Internet architecture?",
      "options": {
        "A": "It provides IP address allocation services",
        "B": "It is a security technique that ensures security and privacy in networks",
        "C": "It is a routing protocol for WAN connections",
        "D": "It provides DNS resolution services"
      },
      "correct_answer": "B",
      "explanation": "IPSec (Internet Protocol Security) is listed in the document as one of the 'various techniques of ensuring security and privacy in networks.' It provides encryption and authentication at the Network Layer."
    },
    {
      "id": 275,
      "topic": "Radio Communication",
      "question": "What does 'Ubiquitous Mobility' mean as an advantage of radio communication?",
      "options": {
        "A": "Radio signals are everywhere and unavoidable",
        "B": "Radio enables connectivity for people on the move, whether in a car, train, or walking",
        "C": "Mobile phones can access radio everywhere in the world",
        "D": "Radio towers can be moved to any location"
      },
      "correct_answer": "B",
      "explanation": "Ubiquitous Mobility refers to radio's ability to provide connectivity to people who are moving—whether in a car, on a train, or walking. This mobility is a fundamental advantage that wired networks cannot match."
    },
    {
      "id": 276,
      "topic": "Grid Computing",
      "question": "What does it mean that a Grid is 'Decentralized' with 'middleware' managing operations?",
      "options": {
        "A": "A single powerful server manages all resources",
        "B": "No single authority governs all operations; middleware software manages connections between users and heterogeneous resources",
        "C": "A elected committee of institutions governs the grid",
        "D": "Decentralized means there is no security management"
      },
      "correct_answer": "B",
      "explanation": "Decentralization in grid computing means there is no single authority that governs all operations. Instead, a 'middleware' layer of software abstracts away the heterogeneous underlying systems and manages connections between users and resources."
    },
    {
      "id": 277,
      "topic": "Digital Communication",
      "question": "What is the role of SWIFT network in digital communication applications?",
      "options": {
        "A": "It is a social media network for swift communication",
        "B": "It is a global financial network used for securely moving trillions of dollars daily in online banking",
        "C": "It is a satellite-based internet provider",
        "D": "It is a web protocol for secure transactions"
      },
      "correct_answer": "B",
      "explanation": "SWIFT (Society for Worldwide Interbank Financial Telecommunication) is mentioned in the context of online banking as part of the global financial network that securely moves trillions of USD daily between financial institutions."
    },
    {
      "id": 278,
      "topic": "Data Encapsulation",
      "question": "At the Physical Layer, what is the final product of the encapsulation process that gets transmitted?",
      "options": {
        "A": "Frames",
        "B": "Packets",
        "C": "Segments",
        "D": "A stream of Bits (1s and 0s)"
      },
      "correct_answer": "D",
      "explanation": "The Physical Layer is the final step of encapsulation. It converts the Frame from the Data Link Layer into a stream of Bits (1s and 0s) to be sent over the physical transmission medium."
    },
    {
      "id": 279,
      "topic": "Network Transmitters",
      "question": "Why do high-speed optical transmitters require robust cooling in data centers?",
      "options": {
        "A": "Optical signals are weakened by heat",
        "B": "High-speed optical transmitters generate significant heat during operation",
        "C": "Cooling prevents dust accumulation on fiber connectors",
        "D": "Laser safety regulations require specific temperature ranges"
      },
      "correct_answer": "B",
      "explanation": "The document lists 'Power Consumption' as a limitation of high-speed optical transmitters, noting that they 'generate significant heat, requiring robust cooling in data centers' to maintain proper operating temperatures."
    },
    {
      "id": 280,
      "topic": "Micro-Computer Networks",
      "question": "In a Client-Server micro-computer network, what roles do the servers play?",
      "options": {
        "A": "Servers are passive devices that only store data",
        "B": "Servers perform as service providers such as file servers and email servers",
        "C": "Servers act as both client and server simultaneously",
        "D": "Servers are the only devices that can send data"
      },
      "correct_answer": "B",
      "explanation": "In a Client-Server micro-computer network, some machines perform as service providers (servers), such as file servers (storing and sharing files) and email servers (managing email delivery), while other machines make requests to them (clients)."
    },
    {
      "id": 281,
      "topic": "Grid Computing - Architecture",
      "question": "What specific example of a grid application is described in the Application Layer of Grid Computing?",
      "options": {
        "A": "Web browsing",
        "B": "Simulations, computations, and analyses where scientists perform their work",
        "C": "Email and messaging",
        "D": "Video streaming and media distribution"
      },
      "correct_answer": "B",
      "explanation": "The Application Layer contains actual applications developed and executed on top of the grid environment, such as simulations, computations, and analyses. The document notes 'this is where a scientist performs his work and sees the benefit of using grids.'"
    },
    {
      "id": 282,
      "topic": "OSI Model",
      "question": "SSL/TLS and JPEG are given as examples of which OSI layer?",
      "options": {
        "A": "Application Layer",
        "B": "Session Layer",
        "C": "Presentation Layer",
        "D": "Transport Layer"
      },
      "correct_answer": "C",
      "explanation": "SSL/TLS (security/encryption) and JPEG (image format) are given as examples of the Presentation Layer (Layer 6), which manages data encryption and formatting/translation."
    },
    {
      "id": 283,
      "topic": "Network Communication",
      "question": "What is the result of the 'Addressing' step during the encapsulation process?",
      "options": {
        "A": "Data is compressed to reduce size",
        "B": "Each packet receives 'headers' containing the IP and MAC addresses of the destination node",
        "C": "Packets are numbered for ordered delivery",
        "D": "Data is encrypted with a session key"
      },
      "correct_answer": "B",
      "explanation": "During the Addressing step of encapsulation, each packet receives 'headers' containing the IP address and MAC address of the destination node. This addressing information is critical for routing and delivering the packet correctly."
    },
    {
      "id": 284,
      "topic": "Networking Principles",
      "question": "What is the 'Layering' principle in networking as described in the Core Principles table?",
      "options": {
        "A": "Physically layering cables for protection",
        "B": "Breaking communication into independent levels, with OSI & TCP/IP Models as key components",
        "C": "Adding layers of security to a network",
        "D": "Building networks in multiple physical floors"
      },
      "correct_answer": "B",
      "explanation": "According to the Core Principles table, the 'Layering' principle is described as 'Breaking communication into independent levels,' with 'OSI & TCP/IP Models' as the Key Components that implement this principle."
    },
    {
      "id": 285,
      "topic": "Digital Communication",
      "question": "According to the document, what is a 'Cybersecurity Threat' challenge specific to 2026 in digital communication?",
      "options": {
        "A": "Insufficient internet bandwidth globally",
        "B": "Vulnerability to hacking, ransomware, and state-sponsored data theft is at an all-time high in 2026",
        "C": "Outdated encryption standards can no longer protect data",
        "D": "Digital devices are too fragile for secure communication"
      },
      "correct_answer": "B",
      "explanation": "The document specifically notes that in 2026, 'Vulnerability to hacking, ransomware, and state-sponsored data theft is at an all-time high,' highlighting cybersecurity as a growing and critical challenge for digital communication."
    },
    {
      "id": 286,
      "topic": "Internet Architecture",
      "question": "What is the role of DNS in the Internet architecture?",
      "options": {
        "A": "DNS provides routing tables for packet forwarding",
        "B": "DNS translates domain names into IP addresses",
        "C": "DNS manages TCP connections between hosts",
        "D": "DNS provides security certificates for websites"
      },
      "correct_answer": "B",
      "explanation": "DNS (Domain Name System) translates human-friendly domain names (like example.com) into their corresponding IP addresses. This allows users to use memorable names rather than numerical IP addresses to access internet resources."
    },
    {
      "id": 287,
      "topic": "Gateways",
      "question": "What is an 'Application and Protocol Gateway'?",
      "options": {
        "A": "A firewall that filters application traffic",
        "B": "A gateway that enables communication between two networks using different protocols, such as translating legacy system protocols to IP",
        "C": "A software application that simulates network connectivity",
        "D": "A router that handles application-layer traffic"
      },
      "correct_answer": "B",
      "explanation": "An Application and Protocol Gateway enables communication between two networks that use different protocols, for example translating protocols used in a legacy system to modern IP-based protocols, enabling interoperability."
    },
    {
      "id": 288,
      "topic": "LAN",
      "question": "What does LAN being 'typically controlled by a single entity' offer?",
      "options": {
        "A": "Limited scalability",
        "B": "Strict network security and flexible management of policies",
        "C": "Higher latency due to single point of control",
        "D": "Reduced bandwidth for all users"
      },
      "correct_answer": "B",
      "explanation": "When a LAN is controlled by a single entity (like a company or university), it offers the advantage of strict network security policies and flexible management of network configurations, user access, and quality of service settings."
    },
    {
      "id": 289,
      "topic": "Radio Communication",
      "question": "Which radio technology is mentioned as connecting wireless earbuds, smartwatches, and car audio systems?",
      "options": {
        "A": "Wi-Fi",
        "B": "5G",
        "C": "Bluetooth",
        "D": "Zigbee"
      },
      "correct_answer": "C",
      "explanation": "Bluetooth is listed as a real-world application of radio communication, specifically for short-range connections that link wireless earbuds, smartwatches, and car audio systems. It is described as 'short-range radio' in the document."
    },
    {
      "id": 290,
      "topic": "Network History",
      "question": "Why did the transition from IPv4 to IPv6 become necessary?",
      "options": {
        "A": "IPv4 had security vulnerabilities that IPv6 resolved",
        "B": "Due to lack of addresses in IPv4 format as billions of devices connected to the internet",
        "C": "IPv6 offers faster routing than IPv4",
        "D": "IPv4 was incompatible with wireless networks"
      },
      "correct_answer": "B",
      "explanation": "The document explicitly states that 'Transition from IPv4 to IPv6 was needed due to lack of addresses in the latter format.' The 32-bit IPv4 address space (~4.3 billion addresses) was insufficient for the billions of Internet-connected devices."
    },
    {
      "id": 291,
      "topic": "Bridges",
      "question": "What is a VLAN and how do bridges support it?",
      "options": {
        "A": "A Virtual LAN; bridges support VLAN tags to create logical partitions within a physical network",
        "B": "A Very Large Area Network; bridges extend network range",
        "C": "A Verified LAN; bridges authenticate VLAN membership",
        "D": "A Video LAN; bridges manage video streaming"
      },
      "correct_answer": "A",
      "explanation": "A VLAN (Virtual Local Area Network) is a logical partition within a physical network. The document states that bridges support 'VLAN tags to create logical partitions within a physical network,' allowing multiple virtual networks to exist on the same physical infrastructure."
    },
    {
      "id": 292,
      "topic": "Network Media",
      "question": "What is the document's definition of 'Network Communication Media' or 'Transmission Media'?",
      "options": {
        "A": "The software protocols used to manage network data flow",
        "B": "The means used to transmit data from one network device to another",
        "C": "The physical hardware that stores network configuration",
        "D": "The management interface for monitoring network traffic"
      },
      "correct_answer": "B",
      "explanation": "The document defines Network Communication Media (Transmission Media) as 'the means used to transmit data from one network device to another.' It encompasses both guided (wired) and unguided (wireless) media."
    },
    {
      "id": 293,
      "topic": "Encapsulation in OSI",
      "question": "What information does each 'header' added during encapsulation contain?",
      "options": {
        "A": "The actual user data being transmitted",
        "B": "Control information for that layer, such as IP addresses at the Network Layer and MAC addresses at the Data Link Layer",
        "C": "Only error-checking information",
        "D": "The encryption key for securing the data"
      },
      "correct_answer": "B",
      "explanation": "Each header added during encapsulation contains control information specific to that layer. For example, the Network Layer adds headers with IP addresses, while the Data Link Layer adds headers with MAC addresses. This control information guides processing at the corresponding layer of the receiving device."
    },
    {
      "id": 294,
      "topic": "Ring Topology",
      "question": "Why does a single break in a Ring topology's cable 'disable all network operation'?",
      "options": {
        "A": "Because rings use a central device that fails when the cable breaks",
        "B": "Because data travels in one direction around the ring; a break creates an open circuit preventing the signal from completing the loop",
        "C": "Because ring topology cables carry electrical power in addition to data",
        "D": "Because the ring uses a shared bus that all nodes depend on"
      },
      "correct_answer": "B",
      "explanation": "In a single Ring topology, data travels around the loop in one direction. If the ring is broken at any point, the circular path is interrupted, creating an open circuit. There is no alternative path, so no data can reach any node past the break point."
    },
    {
      "id": 295,
      "topic": "Satellite Communication",
      "question": "What is the key advantage of LEO satellites over GEO satellites for internet services?",
      "options": {
        "A": "LEO satellites cover a larger geographic area",
        "B": "LEO satellites provide low latency (less than 20ms) compared to GEO's over 500ms",
        "C": "LEO satellites are cheaper to launch",
        "D": "LEO satellites have higher bandwidth per satellite"
      },
      "correct_answer": "B",
      "explanation": "The key advantage of LEO (Low Earth Orbit) satellites for internet services is their low latency (under 20ms) due to their proximity (approximately 550km altitude), compared to GEO satellites at 36,000km which have latency exceeding 500ms."
    },
    {
      "id": 296,
      "topic": "Network History - Modern Era",
      "question": "What modern networking technologies characterize the 21st century era according to the document?",
      "options": {
        "A": "Return to circuit switching and mainframes",
        "B": "Higher speeds, mobile technologies, scalability, software-defined networking, 5G, and Cloud Computing",
        "C": "Focus on reducing energy consumption only",
        "D": "Replacement of all wireless with wired connections"
      },
      "correct_answer": "B",
      "explanation": "The document describes the 21st century as characterized by higher speeds, mobile technologies, and scalability. Current technologies include software-defined networking, 5G (with 6G emerging), and Cloud Computing."
    },
    {
      "id": 297,
      "topic": "Grid Computing",
      "question": "How does Grid Computing describe its VO (Virtual Organization) concept with a meteorologist example?",
      "options": {
        "A": "Meteorologists access a single centralized weather supercomputer",
        "B": "A group of meteorologists from five universities join forces to perform a climate simulation, pooling computing and storage resources from their local servers",
        "C": "Meteorologists outsource their computing to a commercial cloud provider",
        "D": "Weather data is stored in a central data center for all researchers"
      },
      "correct_answer": "B",
      "explanation": "The document uses this specific example to illustrate a Virtual Organization: meteorologists from five universities join forces for a climate simulation, pooling the computing and storage resources of their respective local servers—a collaborative VO."
    },
    {
      "id": 298,
      "topic": "Network Communication",
      "question": "What happens to data packets during the 'Transmission' step of the encapsulation process?",
      "options": {
        "A": "All packets travel together in a fixed sequence",
        "B": "Packets travel independently over the network",
        "C": "Packets are held until all of them are ready to be sent together",
        "D": "Packets are encrypted before transmission"
      },
      "correct_answer": "B",
      "explanation": "During the Transmission step, packets travel independently over the network. Because they are individually addressed and routed, different packets from the same message may take different paths and arrive at different times."
    },
    {
      "id": 299,
      "topic": "Guided Media - Fiber Optic",
      "question": "What does the document say about the advantage of the latest SMF (Single Mode Fiber) capabilities?",
      "options": {
        "A": "Latest SMFs are capable of 10 Gbps over 10km",
        "B": "Latest SMFs are capable of 800Gbps to 1.2Tbps with PAM4/QAM encoding",
        "C": "Latest SMFs are capable of 100 Gbps over 100km",
        "D": "Latest SMFs are capable of 400 Gbps with NRZ encoding"
      },
      "correct_answer": "B",
      "explanation": "The document states that 'Latest SMFs are capable of 800Gbps to 1.2Tbps with PAM4/QAM encoding,' demonstrating the extraordinary data capacity achievable with modern single-mode fiber technology."
    },
    {
      "id": 300,
      "topic": "Layered Protocol Design - Summary",
      "question": "Why is the TCP/IP model described as the 'real-life implementation that actually runs the internet' while the OSI model is more of an 'educational tool'?",
      "options": {
        "A": "TCP/IP is patented and required by all ISPs by law",
        "B": "TCP/IP is the operational protocol suite deployed on actual internet infrastructure; the OSI model is a conceptual framework used to explain and understand network communication",
        "C": "The OSI model is newer and not yet widely deployed",
        "D": "TCP/IP is a subset of the OSI model used only for IPv4"
      },
      "correct_answer": "B",
      "explanation": "The OSI model is a conceptual, seven-layer framework developed by ISO as a reference model to explain how network communication is structured. TCP/IP, in contrast, is the actual operational protocol suite that has been deployed on internet infrastructure and runs the internet as we know it. The document calls OSI a 'conceptual model' while TCP/IP is the 'operational system.'"
    }
  ]


def analyze_exam_topics(questions):
    """Analyze and categorize exam questions by topic"""
    topics = {}
    for q in questions:
        topic = q.get('topic', 'General')
        topics[topic] = topics.get(topic, 0) + 1
    return topics

def initialize_exam_state(questions=None, restore_progress=False):
    """Initialize or reset the exam state"""
    if questions is None:
        questions = load_questions_from_json()
    
    if restore_progress and st.session_state.get('questions_loaded', False):
        st.info("🔄 Restored your exam progress")
    else:
        st.session_state.questions = questions
        st.session_state.current_question = 0
        st.session_state.score = 0
        st.session_state.answered = False
        st.session_state.user_answers = [None] * len(questions)
        st.session_state.exam_completed = False
        st.session_state.topics = analyze_exam_topics(questions)
        st.session_state.questions_loaded = True
    
    save_session_state()

def parse_uploaded_json(uploaded_file):
    """Parse uploaded JSON file and extract questions"""
    try:
        content = uploaded_file.read()
        try:
            data = json.loads(content.decode('utf-8'))
        except UnicodeDecodeError:
            try:
                data = json.loads(content.decode('latin-1'))
            except:
                st.error("❌ Could not decode the file. Please use UTF-8 encoding.")
                return None
        
        questions = extract_questions_from_data(data)
        
        if questions:
            st.success(f"✅ Successfully loaded {len(questions)} valid questions!")
            return questions
        else:
            st.error("❌ No valid questions found in the uploaded file. Please check the format.")
            return None
        
    except json.JSONDecodeError as e:
        st.error(f"❌ Invalid JSON format: {e}")
        return None
    except Exception as e:
        st.error(f"❌ Error parsing JSON file: {e}")
        return None

def save_uploaded_file(uploaded_file):
    """Save uploaded file locally for the specific user"""
    try:
        filepath = get_user_questions_file()
        with open(filepath, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success(f"✅ File saved successfully to your personal profile!")
        return True
    except Exception as e:
        st.error(f"❌ Error saving file: {e}")
        return False

def main():
    st.set_page_config(page_title="EXAM QUESTIONS", page_icon="💻", layout="wide", initial_sidebar_state="expanded")

    st.sidebar.header("👤 User Login")
    username_input = st.sidebar.text_input("Enter your Username:", value=st.session_state.get('username', ''))
    
    if not username_input.strip():
        st.title("💻 Multi-User Exam Application")
        st.warning("👈 Please enter a Username in the sidebar to start.")
        return
        
    if st.session_state.get('username') != username_input.strip():
        st.session_state.username = username_input.strip()
        keys_to_clear = ['questions', 'current_question', 'score', 'answered', 'user_answers', 'exam_completed', 'topics', 'questions_loaded', 'last_uploaded_file_name']
        for key in keys_to_clear:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()

    if 'questions_loaded' not in st.session_state:
        saved_session = load_session_state()
        if saved_session:
            for key, value in saved_session.items():
                st.session_state[key] = value
            st.success(f"🔁 Welcome back, **{st.session_state.username}**! Restored your previous exam session.")
        else:
            initialize_exam_state()
            st.success(f"👋 Welcome, **{st.session_state.username}**! Started a new exam session.")
    
    st.title(f"💻 Exam - Logged in as: {st.session_state.username}")
    st.markdown("### Your progress is automatically saved! Leave and return anytime.")
    st.info("💾 **Auto-save enabled**: Your progress is safely linked to your username.")
    
    with st.expander("📁 Upload Your JSON Question File", expanded=False):
        uploaded_file = st.file_uploader("Choose a JSON file", type="json", key="file_uploader")
        
        if uploaded_file is not None:
            questions = parse_uploaded_json(uploaded_file)
            if questions:
                st.session_state.last_uploaded_file_name = uploaded_file.name
                current_questions = st.session_state.get('questions', [])
                if len(current_questions) == len(questions):
                    st.info("📚 Questions updated while preserving your progress!")
                    st.session_state.questions = questions
                else:
                    st.warning("🔄 Question set changed - resetting progress")
                    initialize_exam_state(questions)
                save_session_state()
                st.rerun()
        
        if uploaded_file is not None:
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 Reload Uploaded Questions", type="primary"):
                    uploaded_file.seek(0)
                    questions = parse_uploaded_json(uploaded_file)
                    if questions:
                        initialize_exam_state(questions)
                        st.rerun()
            with col2:
                if st.button("💾 Save File Locally to Profile"):
                    save_uploaded_file(uploaded_file)
    
    with st.expander("📝 Or Paste JSON Directly", expanded=False):
        json_text = st.text_area("Paste your JSON here:", height=200, key="json_text_area")
        if st.button("📥 Load from Text", type="secondary"):
            if json_text.strip():
                try:
                    fake_file = io.BytesIO(json_text.encode('utf-8'))
                    fake_file.name = "pasted_json.json"
                    questions = parse_uploaded_json(fake_file)
                    if questions:
                        initialize_exam_state(questions)
                        st.rerun()
                except Exception as e:
                    st.error(f"❌ Error parsing JSON text: {e}")
    
    if not st.session_state.get('questions'):
        st.error("❌ No valid exam questions available.")
        return
    
    st.write("---")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Questions", len(st.session_state.questions))
    with col2:
        st.metric("Topics Covered", len(st.session_state.topics))
    with col3:
        if not st.session_state.exam_completed:
            current_attempted = sum(1 for ans in st.session_state.user_answers if ans is not None)
            st.metric("Current Score", f"{st.session_state.score}/{current_attempted}")
        else:
            st.metric("Final Score", f"{st.session_state.score}/{len(st.session_state.questions)}")
    with col4:
        if st.button("🔄 Reset Exam"):
            initialize_exam_state(st.session_state.questions)
            st.rerun()
    
    answered_count = sum(1 for ans in st.session_state.user_answers if ans is not None)
    st.write(f"**Progress:** {answered_count}/{len(st.session_state.questions)} questions answered")
    
    with st.sidebar:
        st.header("📊 Exam Progress")
        current_score = st.session_state.score
        total_questions = len(st.session_state.questions)
        
        if not st.session_state.exam_completed:
            progress = answered_count / total_questions
            score_percentage = (current_score / answered_count) * 100 if answered_count > 0 else 0
        else:
            progress = 1.0
            score_percentage = (current_score / total_questions) * 100
        
        st.write(f"**Score:** {current_score}/{answered_count}")
        st.write(f"**Accuracy:** {score_percentage:.1f}%")
        st.progress(progress)
        
        st.header("💾 Session")
        if st.button("💾 Save Progress Now", use_container_width=True):
            save_session_state()
            st.success("Progress saved!")
        
        if st.button("🗑️ Clear My Saved Session", use_container_width=True):
            session_file = get_session_file()
            if os.path.exists(session_file):
                os.remove(session_file)
            st.success("Your saved session was cleared!")
            time.sleep(1)
            for key in ['questions_loaded']:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()
        
        st.header("🎯 Controls")
        if st.button("🔀 Shuffle Questions", use_container_width=True):
            random.shuffle(st.session_state.questions)
            st.session_state.current_question = 0
            st.session_state.answered = False
            save_session_state()
            st.rerun()
    
    if not st.session_state.exam_completed:
        current_q = st.session_state.questions[st.session_state.current_question]
        
        q_topic = current_q.get('topic', 'General')
        q_text = current_q.get('question', '⚠️ [Error: Question text missing from data]')
        q_options = current_q.get('options', {'Error': 'No options provided'})
        q_correct = current_q.get('correct_answer', '')
        
        st.subheader(f"📝 Question {st.session_state.current_question + 1}")
        st.markdown(f"**Topic:** {q_topic}")
        if 'page' in current_q:
            st.markdown(f"**Reference:** Page {current_q['page']}")
        
        st.markdown(f"### {q_text}")
        
        if not st.session_state.answered:
            option_labels = list(q_options.keys())
            previous_answer = st.session_state.user_answers[st.session_state.current_question]
            
            user_answer = st.radio(
                "Select your answer:",
                option_labels,
                index=option_labels.index(previous_answer) if previous_answer in option_labels else 0,
                format_func=lambda x: f"{x}. {q_options[x]}",
                key=f"q{st.session_state.current_question}"
            )
            
            col1, col2 = st.columns([1, 4])
            with col1:
                if st.button("🚀 Submit Answer", type="primary"):
                    st.session_state.answered = True
                    st.session_state.user_answers[st.session_state.current_question] = user_answer
                    
                    if user_answer == q_correct:
                        st.session_state.score += 1
                    
                    save_session_state()
                    st.rerun()
        
        else:
            st.write("---")
            user_answer = st.session_state.user_answers[st.session_state.current_question]
            
            if user_answer == q_correct:
                st.success("🎉 **Correct!** Well done!")
            else:
                st.error(f"😞 **Incorrect.** The correct answer is **{q_correct}**")
            
            st.subheader("📋 Answer Review")
            option_labels = list(q_options.keys())
            for option in option_labels:
                option_text = f"{option}. {q_options[option]}"
                if option == q_correct:
                    st.success(f"✅ **{option_text}** - **Correct Answer**")
                elif option == user_answer:
                    st.error(f"❌ **{option_text}** - **Your Answer**")
                else:
                    st.write(f"📝 {option_text}")
            
            st.write("---")
            if 'explanation' in current_q and current_q['explanation']:
                st.subheader("💡 Explanation")
                st.info(current_q['explanation'])
            else:
                st.warning("No explanation available for this question.")
            
            st.write("---")
            col1, col2, col3 = st.columns([1, 1, 1])
            
            with col1:
                if st.session_state.current_question > 0:
                    if st.button("⏮️ Previous Question", use_container_width=True):
                        st.session_state.current_question -= 1
                        st.session_state.answered = False
                        save_session_state()
                        st.rerun()
            
            with col2:
                if st.session_state.current_question < len(st.session_state.questions) - 1:
                    if st.button("⏭️ Next Question", type="primary", use_container_width=True):
                        st.session_state.current_question += 1
                        st.session_state.answered = False
                        save_session_state()
                        st.rerun()
                else:
                    if st.button("🏁 Finish Exam", type="primary", use_container_width=True):
                        st.session_state.exam_completed = True
                        save_session_state()
                        st.rerun()
            
            with col3:
                if st.button("🔄 Try Again", use_container_width=True):
                    if user_answer == q_correct:
                        st.session_state.score -= 1 
                    st.session_state.answered = False
                    st.session_state.user_answers[st.session_state.current_question] = None
                    save_session_state()
                    st.rerun()
    
    else:
        st.balloons()
        st.success("## 🎉 Exam Completed!")
        
        final_score = st.session_state.score
        total_questions = len(st.session_state.questions)
        score_percentage = (final_score / total_questions) * 100
        
        st.subheader("📈 Final Exam Results")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Questions", total_questions)
        with col2:
            st.metric("Correct Answers", final_score)
        with col3:
            st.metric("Final Score", f"{score_percentage:.1f}%")
        
        st.write("---")
        if st.button("🔄 Take Exam Again", type="primary"):
            initialize_exam_state(st.session_state.questions)
            st.rerun()

if __name__ == "__main__":
    main()
