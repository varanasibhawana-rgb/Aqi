import pandas as pd

# Data for Master Location Dataset
# State, District, City, Area, Lat, Long
locations = [
    # Delhi (UT)
    ["Delhi", "New Delhi", "Delhi", "Connaught Place", 28.6315, 77.2167],
    ["Delhi", "New Delhi", "Delhi", "R.K. Puram", 28.5660, 77.1747],
    ["Delhi", "New Delhi", "Delhi", "Mandir Marg", 28.6341, 77.2023],
    ["Delhi", "New Delhi", "Delhi", "North Campus", 28.6841, 77.2117],
    ["Delhi", "North Delhi", "Delhi", "Siri Fort", 28.5528, 77.2198],
    ["Delhi", "North West Delhi", "Delhi", "Rohini", 28.7041, 77.1025],
    ["Delhi", "South West Delhi", "Delhi", "Dwarka Sector 8", 28.5714, 77.0718],
    ["Delhi", "East Delhi", "Delhi", "Anand Vihar", 28.6468, 77.3161],
    ["Delhi", "South Delhi", "Delhi", "Okhla Phase 2", 28.5447, 77.2715],
    ["Delhi", "New Delhi", "Delhi", "Lodhi Road", 28.5919, 77.2273],
    ["Delhi", "South East Delhi", "Delhi", "Nehru Nagar", 28.5678, 77.2505],
    ["Delhi", "North West Delhi", "Delhi", "Wazirpur", 28.6948, 77.1541],
    ["Delhi", "North West Delhi", "Delhi", "Ashok Vihar", 28.6954, 77.1816],
    ["Delhi", "North West Delhi", "Delhi", "Bawana", 28.7909, 77.0678],
    ["Delhi", "West Delhi", "Delhi", "Punjabi Bagh", 28.6702, 77.1264],
    ["Delhi", "West Delhi", "Delhi", "Mundka", 28.6833, 77.0333],
    ["Delhi", "New Delhi", "Delhi", "Nizamuddin", 28.5910, 77.2450],
    ["Delhi", "North Delhi", "Delhi", "Chandni Chowk", 28.6506, 77.2304],
    ["Delhi", "South East Delhi", "Delhi", "Mathura Road", 28.5701, 77.2629],
    ["Delhi", "South West Delhi", "Delhi", "IGIA T3", 28.5562, 77.0851],

    # Maharashtra
    ["Maharashtra", "Mumbai City", "Mumbai", "Colaba", 18.9067, 72.8147],
    ["Maharashtra", "Mumbai City", "Mumbai", "Worli", 19.0176, 72.8172],
    ["Maharashtra", "Mumbai City", "Mumbai", "Byculla", 18.9750, 72.8333],
    ["Maharashtra", "Mumbai Suburban", "Mumbai", "Bandra Kurla Complex", 19.0664, 72.8682],
    ["Maharashtra", "Mumbai Suburban", "Mumbai", "Andheri West", 19.1171, 72.8336],
    ["Maharashtra", "Mumbai Suburban", "Mumbai", "Kandivali West", 19.2062, 72.8354],
    ["Maharashtra", "Mumbai Suburban", "Mumbai", "Powai", 19.1176, 72.9060],
    ["Maharashtra", "Mumbai Suburban", "Mumbai", "Vile Parle", 19.1000, 72.8400],
    ["Maharashtra", "Mumbai Suburban", "Mumbai", "Kurla", 19.0600, 72.8900],
    ["Maharashtra", "Mumbai Suburban", "Mumbai", "Borivali East", 19.2297, 72.8601],
    ["Maharashtra", "Pune", "Pune", "Shivajinagar", 18.5302, 73.8474],
    ["Maharashtra", "Pune", "Pune", "Hadapsar", 18.5089, 73.9259],
    ["Maharashtra", "Pune", "Pune", "Kothrud", 18.5074, 73.8077],
    ["Maharashtra", "Pune", "Pune", "Viman Nagar", 18.5679, 73.9143],
    ["Maharashtra", "Pune", "Pune", "Katraj", 18.4529, 73.8543],
    ["Maharashtra", "Nagpur", "Nagpur", "Civil Lines", 21.1539, 79.0731],
    ["Maharashtra", "Nagpur", "Nagpur", "Manish Nagar", 21.0967, 79.0856],
    ["Maharashtra", "Nagpur", "Nagpur", "Hingna Road", 21.1167, 79.0000],
    ["Maharashtra", "Thane", "Thane", "Majiwada", 19.2198, 72.9781],
    ["Maharashtra", "Thane", "Thane", "Kapurbawadi", 19.2185, 72.9814],

    # Karnataka
    ["Karnataka", "Bengaluru Urban", "Bangalore", "MG Road", 12.9745, 77.6074],
    ["Karnataka", "Bengaluru Urban", "Bangalore", "Indiranagar", 12.9784, 77.6408],
    ["Karnataka", "Bengaluru Urban", "Bangalore", "Whitefield", 12.9698, 77.7500],
    ["Karnataka", "Bengaluru Urban", "Bangalore", "Electronic City", 12.8399, 77.6770],
    ["Karnataka", "Bengaluru Urban", "Bangalore", "JP Nagar", 12.9063, 77.5857],
    ["Karnataka", "Bengaluru Urban", "Bangalore", "Hebbal", 13.0354, 77.5988],
    ["Karnataka", "Bengaluru Urban", "Bangalore", "BTM Layout", 12.9165, 77.6101],
    ["Karnataka", "Bengaluru Urban", "Bangalore", "Yeshwanthpur", 13.0235, 77.5540],
    ["Karnataka", "Bengaluru Urban", "Bangalore", "Koramangala", 12.9352, 77.6245],
    ["Karnataka", "Bengaluru Urban", "Bangalore", "Peenya", 13.0329, 77.5273],

    # West Bengal
    ["West Bengal", "Kolkata", "Kolkata", "Park Street", 22.5530, 88.3520],
    ["West Bengal", "Kolkata", "Kolkata", "Victoria Memorial", 22.5448, 88.3426],
    ["West Bengal", "Kolkata", "Kolkata", "Salt Lake Sector V", 22.5714, 88.4348],
    ["West Bengal", "Kolkata", "Kolkata", "Ballygunge", 22.5271, 88.3653],
    ["West Bengal", "Kolkata", "Kolkata", "Jadavpur", 22.4996, 88.3702],
    ["West Bengal", "Kolkata", "Kolkata", "Shyambazar", 22.6010, 88.3712],
    ["West Bengal", "Kolkata", "Kolkata", "Howrah Bridge", 22.5851, 88.3468],
    ["West Bengal", "Kolkata", "Kolkata", "Tollygunge", 22.4936, 88.3475],
    ["West Bengal", "Kolkata", "Kolkata", "New Town", 22.5849, 88.4731],
    ["West Bengal", "Kolkata", "Kolkata", "Behala", 22.4975, 88.3131],

    # Tamil Nadu
    ["Tamil Nadu", "Chennai", "Chennai", "Marina Beach", 13.0489, 80.2817],
    ["Tamil Nadu", "Chennai", "Chennai", "T Nagar", 13.0418, 80.2337],
    ["Tamil Nadu", "Chennai", "Chennai", "Kodambakkam", 13.0519, 80.2223],
    ["Tamil Nadu", "Chennai", "Chennai", "Velachery", 12.9791, 80.2184],
    ["Tamil Nadu", "Chennai", "Chennai", "Adyar", 13.0012, 80.2565],
    ["Tamil Nadu", "Chennai", "Chennai", "Anna Nagar", 13.0850, 80.2101],
    ["Tamil Nadu", "Chennai", "Chennai", "Guindy", 13.0067, 80.2206],
    ["Tamil Nadu", "Chennai", "Chennai", "Porur", 13.0382, 80.1544],
    ["Tamil Nadu", "Coimbatore", "Coimbatore", "RS Puram", 11.0116, 76.9472],
    ["Tamil Nadu", "Coimbatore", "Coimbatore", "Gandhipuram", 11.0168, 76.9667],

    # Telangana
    ["Telangana", "Hyderabad", "Hyderabad", "Banjara Hills", 17.4156, 78.4347],
    ["Telangana", "Hyderabad", "Hyderabad", "Jubilee Hills", 17.4326, 78.4071],
    ["Telangana", "Hyderabad", "Hyderabad", "Gachibowli", 17.4401, 78.3489],
    ["Telangana", "Hyderabad", "Hyderabad", "Charminar Area", 17.3616, 78.4747],
    ["Telangana", "Hyderabad", "Hyderabad", "Hitech City", 17.4474, 78.3762],
    ["Telangana", "Hyderabad", "Hyderabad", "Secunderabad", 17.4447, 78.4983],
    ["Telangana", "Hyderabad", "Hyderabad", "Kukatpally", 17.4875, 78.3953],
    ["Telangana", "Hyderabad", "Hyderabad", "Ameerpet", 17.4375, 78.4482],
    ["Telangana", "Hyderabad", "Hyderabad", "Uppal", 17.4022, 78.5601],
    ["Telangana", "Hyderabad", "Hyderabad", "Abids", 17.3891, 78.4744],

    # Gujarat
    ["Gujarat", "Ahmedabad", "Ahmedabad", "Manek Chowk", 23.0248, 72.5855],
    ["Gujarat", "Ahmedabad", "Ahmedabad", "Navrangpura", 23.0371, 72.5623],
    ["Gujarat", "Ahmedabad", "Ahmedabad", "Satellite", 23.0286, 72.5245],
    ["Gujarat", "Ahmedabad", "Ahmedabad", "Bopal", 23.0338, 72.4634],
    ["Gujarat", "Surat", "Surat", "Adajan", 21.1960, 72.7937],
    ["Gujarat", "Surat", "Surat", "Varachha", 21.2000, 72.8500],
    ["Gujarat", "Vadodara", "Vadodara", "Alkapuri", 22.3110, 73.1706],

    # Uttar Pradesh
    ["Uttar Pradesh", "Lucknow", "Lucknow", "Hazratganj", 26.8500, 80.9500],
    ["Uttar Pradesh", "Lucknow", "Lucknow", "Gomti Nagar", 26.8500, 81.0000],
    ["Uttar Pradesh", "Lucknow", "Lucknow", "Alambagh", 26.8167, 80.9167],
    ["Uttar Pradesh", "Kanpur Nagar", "Kanpur", "Civil Lines", 26.4670, 80.3500],
    ["Uttar Pradesh", "Kanpur Nagar", "Kanpur", "Kidwai Nagar", 26.4251, 80.3400],
    ["Uttar Pradesh", "Varanasi", "Varanasi", "Dashashwamedh", 25.3069, 83.0101],
    ["Uttar Pradesh", "Agra", "Agra", "Taj Mahal Area", 27.1751, 78.0421],
    ["Uttar Pradesh", "Gautam Buddha Nagar", "Noida", "Sector 62", 28.6210, 77.3627],
    ["Uttar Pradesh", "Gautam Buddha Nagar", "Noida", "Sector 125", 28.5446, 77.3326],
    ["Uttar Pradesh", "Ghaziabad", "Ghaziabad", "Vasundhara", 28.6657, 77.3712],
    ["Uttar Pradesh", "Ghaziabad", "Ghaziabad", "Indirapuram", 28.6429, 77.3601],

    # Rajasthan
    ["Rajasthan", "Jaipur", "Jaipur", "Pink City", 26.9200, 75.8200],
    ["Rajasthan", "Jaipur", "Jaipur", "Malviya Nagar", 26.8500, 75.8000],
    ["Rajasthan", "Jodhpur", "Jodhpur", "Sardarpura", 26.2798, 73.0104],
    ["Rajasthan", "Udaipur", "Udaipur", "City Palace Area", 24.5764, 73.6835],

    # Bihar
    ["Bihar", "Patna", "Patna", "Gandhi Maidan", 25.6179, 85.1414],
    ["Bihar", "Patna", "Patna", "Boring Road", 25.6200, 85.1200],
    ["Bihar", "Gaya", "Gaya", "Bodh Gaya", 24.6961, 84.9913],

    # Punjab / Haryana
    ["Punjab", "Amritsar", "Amritsar", "Golden Temple Area", 31.6200, 74.8765],
    ["Punjab", "Ludhiana", "Ludhiana", "Model Town", 30.9000, 75.8500],
    ["Haryana", "Gurgaon", "Gurgaon", "Cyber City", 28.4900, 77.0900],
    ["Haryana", "Gurgaon", "Gurgaon", "Sohna Road", 28.4000, 77.0500],
    ["Chandigarh", "Chandigarh", "Chandigarh", "Sector 17", 30.7333, 76.7794],

    # Kerala
    ["Kerala", "Thiruvananthapuram", "Thiruvananthapuram", "Varkala", 8.7300, 76.7100],
    ["Kerala", "Ernakulam", "Kochi", "Fort Kochi", 9.9667, 76.2444],
    ["Kerala", "Ernakulam", "Kochi", "Marine Drive", 9.9800, 76.2700],

    # Andhra / Odisha
    ["Andhra Pradesh", "Visakhapatnam", "Visakhapatnam", "Rushikonda", 17.7816, 83.3855],
    ["Odisha", "Khurda", "Bhubaneswar", "Patia", 20.3507, 85.8152],

    # Assam
    ["Assam", "Kamrup Metropolitan", "Guwahati", "Paltan Bazaar", 26.1700, 91.7500],
]

df = pd.DataFrame(locations, columns=["State", "District", "City", "Area", "Lat", "Long"])
df.to_csv("master_locations.csv", index=False)
print("SUCCESS: master_locations.csv created with {} entries.".format(len(df)))
