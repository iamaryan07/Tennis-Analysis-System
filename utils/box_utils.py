def get_centre_of_bbox(bbox):
    x1, y1, x2, y2 = bbox
    return (int((x1 + x2)//2), int((y1 + y2)//2))

def measure_distance(p1, p2):
    return ((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)**0.5

def get_foot_position(bbox):
    return (int((bbox[0] + bbox[2])/2), int(bbox[3]))

def get_closest_keypoint_index(point, keypoints, keypoint_indices):
    closest_distance = float('inf')
    keypoint_ind = keypoint_indices[0]
    
    for keypoint_index in keypoint_indices:
        keypoint = keypoints[keypoint_index*2], keypoints[keypoint_index*2+1]
        distance = measure_distance(keypoint, point)
        if distance < closest_distance:
            closest_distance = distance
            keypoint_ind = keypoint_index

    return keypoint_ind

def get_height_of_bbox(bbox):
    return bbox[3] - bbox[1]

def measure_xy_distance(point1, point2):
    return (abs(point1[0]-point2[0]), abs(point1[1]-point2[1]))

def get_center_of_bbox(bbox):
    return ((int((bbox[0]+bbox[2])/2), int((bbox[1]+bbox[3])/2)))