# import cv2
# import constants
# from utils import convert_meter_to_pixel, convert_pixel_to_meter, get_foot_position, get_closest_keypoint_index, get_height_of_bbox, measure_xy_distance, get_center_of_bbox, measure_distance
# import numpy as np

# class MiniCourt:
#     def __init__(self, frame):
#         self.drawing_rectangle_width = 250
#         self.drawing_rectangle_height = 500
#         self.buffer = 50
#         self.padding_court = 20

#         self.set_canvas_background_box_position(frame)
#         self.set_mini_court_positions()
#         self.set_court_drawing_keypoints()
#         self.set_court_lines()

#     def get_mini_court_coordinates(self, object_position, closest_keypoint, closest_keypoint_index, player_height_in_pixels, player_height_in_meters):
#         distance_from_keypoint_x_pixel, distance_from_keypoint_y_pixel = measure_xy_distance(object_position, closest_keypoint)

#         # convert pixel distance to meter
#         distance_from_keypoint_x_meter = convert_pixel_to_meter(distance_from_keypoint_x_pixel, player_height_in_pixels, player_height_in_meters)
#         distance_from_keypoint_y_meter = convert_pixel_to_meter(distance_from_keypoint_y_pixel, player_height_in_pixels, player_height_in_meters)

#         # convert to mini court coordinates
#         mini_court_x_distance_pixels = self.meter_to_pixel(distance_from_keypoint_x_meter)
#         mini_court_y_distance_pixels = self.meter_to_pixel(distance_from_keypoint_y_meter)

#         closest_mini_court_keypoint = (self.drawing_keypoints[closest_keypoint_index*2], self.drawing_keypoints[closest_keypoint_index*2+1])

#         mini_court_player_position = (closest_mini_court_keypoint[0] + mini_court_x_distance_pixels, closest_mini_court_keypoint[1] + mini_court_y_distance_pixels)

#         return mini_court_player_position


#     def meter_to_pixel(self, meter):
#         return convert_meter_to_pixel(meter, self.court_drawing_width, constants.DOUBLE_LINE_WIDTH)

#     def set_court_drawing_keypoints(self):
#         drawing_keypoints = [0]*28

#         # point 1
#         drawing_keypoints[0], drawing_keypoints[1] = int(self.court_start_x), int(self.court_start_y)

#         # point 2
#         drawing_keypoints[2], drawing_keypoints[3] = int(self.court_start_x) + self.meter_to_pixel(constants.DOUBLE_LINE_WIDTH), int(self.court_start_y)

#         # point 3
#         drawing_keypoints[4], drawing_keypoints[5] = int(self.court_start_x), int(self.court_start_y) + self.meter_to_pixel(constants.HALF_COURT_LINE_HEIGHT*2)

#         # point 4
#         drawing_keypoints[6], drawing_keypoints[7] = drawing_keypoints[0] + self.meter_to_pixel(constants.DOUBLE_LINE_WIDTH), drawing_keypoints[5]

#         # point 5
#         drawing_keypoints[8] = drawing_keypoints[0] + self.meter_to_pixel(constants.DOUBLE_ALLY_DIFFERENCE)
#         drawing_keypoints[9] = drawing_keypoints[1]

#         # point 6
#         drawing_keypoints[10] = drawing_keypoints[4] + self.meter_to_pixel(constants.DOUBLE_ALLY_DIFFERENCE)
#         drawing_keypoints[11] = drawing_keypoints[5]

#         # #point 7
#         drawing_keypoints[12] = drawing_keypoints[2] - self.meter_to_pixel(constants.DOUBLE_ALLY_DIFFERENCE)
#         drawing_keypoints[13] = drawing_keypoints[3] 

#         # #point 8
#         drawing_keypoints[14] = drawing_keypoints[6] - self.meter_to_pixel(constants.DOUBLE_ALLY_DIFFERENCE)
#         drawing_keypoints[15] = drawing_keypoints[7]

#         # #point 9
#         drawing_keypoints[16] = drawing_keypoints[8] 
#         drawing_keypoints[17] = drawing_keypoints[9] + self.meter_to_pixel(constants.NO_MANS_LAND_HEIGHT)

#         # # #point 10
#         drawing_keypoints[18] = drawing_keypoints[16] + self.meter_to_pixel(constants.SINGLE_LINE_WIDTH)
#         drawing_keypoints[19] = drawing_keypoints[17]

#         # #point 11
#         drawing_keypoints[20] = drawing_keypoints[10] 
#         drawing_keypoints[21] = drawing_keypoints[11] - self.meter_to_pixel(constants.NO_MANS_LAND_HEIGHT)

#         # # #point 12
#         drawing_keypoints[22] = drawing_keypoints[20] +  self.meter_to_pixel(constants.SINGLE_LINE_WIDTH)
#         drawing_keypoints[23] = drawing_keypoints[21]

#         # # #point 13
#         drawing_keypoints[24] = int((drawing_keypoints[16] + drawing_keypoints[18])/2)
#         drawing_keypoints[25] = drawing_keypoints[17]

#         # # #point 14
#         drawing_keypoints[26] = int((drawing_keypoints[20] + drawing_keypoints[22])/2)
#         drawing_keypoints[27] = drawing_keypoints[21]

#         self.drawing_keypoints = drawing_keypoints

#     def set_court_lines(self):
#         self.lines = [
#             (0, 2),
#             (4, 5),
#             (6, 7),
#             (1, 3),

#             (0, 1),
#             (8, 9),
#             (10, 11),
#             (2, 3)
#         ]

#     def set_mini_court_positions(self):
#         self.court_start_x = self.start_x + self.padding_court
#         self.court_start_y = self.start_y + self.padding_court
#         self.court_end_x = self.end_x - self.padding_court
#         self.court_end_y = self.end_y - self.padding_court
#         self.court_drawing_width = self.court_end_x - self.court_start_x

#     def set_canvas_background_box_position(self, frame):
#         frame = frame.copy()

#         self.end_x = frame.shape[1] - self.buffer
#         self.end_y = self.buffer + self.drawing_rectangle_height
#         self.start_x = self.end_x - self.drawing_rectangle_width
#         self.start_y = self.buffer

#     def draw_background_rectangle(self, frame):
#         shapes = np.zeros_like(frame, np.uint8)

#         cv2.rectangle(shapes, (self.start_x, self.start_y), (self.end_x, self.end_y), (255, 255, 255), cv2.FILLED)
#         out = frame.copy()
#         alpha = 0.5
#         mask = shapes.astype(bool)
#         out[mask] = cv2.addWeighted(frame, alpha, shapes, 1 - alpha, 0)[mask]
#         return out
    
#     def draw_court(self, frame):
#         keypoints = self.drawing_keypoints

#         for i in range(0, len(keypoints), 2):
#             x, y = int(keypoints[i]), int(keypoints[i+1])
#             cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)

#         for line in self.lines:
#             start_point = (int(self.drawing_keypoints[line[0]*2]), int(self.drawing_keypoints[line[0]*2+1]))
#             end_point = (int(self.drawing_keypoints[line[1]*2]), int(self.drawing_keypoints[line[1]*2+1]))
#             cv2.line(frame, start_point, end_point, (0, 0, 0), 2)

#         x1 = int(self.drawing_keypoints[0])
#         y1 = int((self.drawing_keypoints[1] + self.drawing_keypoints[5])//2)
#         x2 = int(self.drawing_keypoints[2])
#         y2 = y1

#         cv2.line(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)

#         return frame
    
#     def draw_mini_court(self, frames):
#         output_video_frames = []

#         for frame in frames:
#             frame = self.draw_background_rectangle(frame)
#             frame = self.draw_court(frame)
#             output_video_frames.append(frame)

#         return output_video_frames
    
#     def get_start_point_of_mini_court(self):
#         return (self.court_start_x, self.court_start_y)
    
#     def get_width_of_mini_court(self):
#         return self.court_drawing_width
    
#     def get_court_drawing_keypoints(self):
#         return self.drawing_keypoints
    
#     def convert_bbox_to_mini_court_coordinates(self, player_detections, ball_detections, original_court_keypoints):
#         output_player_boxes = []
#         output_ball_boxes = []

#         max_player_heights = {}
#         player_heights = {
#             1: constants.PLAYER_1_HEIGHT_METERS,
#             2: constants.PLAYER_2_HEIGHT_METERS
#         }

#         for frame_num, frame in enumerate(player_detections):
#             mini_court_ball_positions = None

#             ball_box = ball_detections[frame_num][1]
#             ball_position = get_center_of_bbox(ball_box)
#             closest_player_id_to_ball = min(frame.keys(), key= lambda x: measure_distance(ball_position, get_center_of_bbox(frame[x])))

#             output_player_boxes_dict = {}

#             for track_id, bbox in frame.items():
#                 foot_position = get_foot_position(bbox)

#                 closest_keypoint_index = get_closest_keypoint_index(foot_position, original_court_keypoints, [0, 1, 2, 3, 8, 9, 10, 11, 12, 13])
#                 closest_keypoint = (original_court_keypoints[closest_keypoint_index*2], original_court_keypoints[closest_keypoint_index*2+1])

#                 # get height of player
#                 height = get_height_of_bbox(bbox)
#                 if track_id not in max_player_heights:
#                     max_player_heights[track_id] = height
#                 else:
#                     max_player_heights[track_id] = max(height, max_player_heights[track_id])                

#                 max_player_height_in_pixels = max_player_heights[track_id]

#                 mini_court_player_position = self.get_mini_court_coordinates(foot_position, closest_keypoint, closest_keypoint_index, max_player_height_in_pixels, player_heights[track_id])
#                 output_player_boxes_dict[track_id] = mini_court_player_position

#                 if closest_player_id_to_ball == track_id:
#                     closest_ball_keypoint_index = get_closest_keypoint_index(ball_position, original_court_keypoints, [0, 1, 2, 3, 8, 9, 10, 11, 12, 13])
#                     closest_ball_keypoint = original_court_keypoints[closest_ball_keypoint_index*2], original_court_keypoints[closest_ball_keypoint_index*2+1]
#                     mini_court_ball_positions = self.get_mini_court_coordinates(ball_position, closest_ball_keypoint, closest_ball_keypoint_index, max_player_height_in_pixels, player_heights[track_id])

#             output_ball_boxes.append({1: mini_court_ball_positions})
#             output_player_boxes.append(output_player_boxes_dict)

#         return output_player_boxes, output_ball_boxes

#     def draw_points_on_mini_court(self, frames, positions, color= (0, 255, 0)):
#         for frame_num, frame in enumerate(frames):
#             for _, position in positions[frame_num].items():
#                 x, y = position
#                 x, y = int(x), int(y)
#                 cv2.circle(frame, (x, y), 5, color, -1)

#         return frames



import cv2
import constants
from utils import convert_meter_to_pixel, convert_pixel_to_meter, get_foot_position, get_closest_keypoint_index, get_height_of_bbox, get_center_of_bbox, measure_distance
import numpy as np

class MiniCourt:
    def __init__(self, frame):
        self.drawing_rectangle_width = 250
        self.drawing_rectangle_height = 500
        self.buffer = 50
        self.padding_court = 20

        self.set_canvas_background_box_position(frame)
        self.set_mini_court_positions()
        self.set_court_drawing_keypoints()
        self.set_court_lines()

    def get_mini_court_coordinates(self, object_position, closest_keypoint, closest_keypoint_index, player_height_in_pixels, player_height_in_meters):
        # Calculate distance with SIGN preserved (not absolute)
        distance_from_keypoint_x_pixel = object_position[0] - closest_keypoint[0]
        distance_from_keypoint_y_pixel = object_position[1] - closest_keypoint[1]

        # convert pixel distance to meter
        distance_from_keypoint_x_meter = convert_pixel_to_meter(distance_from_keypoint_x_pixel, player_height_in_pixels, player_height_in_meters)
        distance_from_keypoint_y_meter = convert_pixel_to_meter(distance_from_keypoint_y_pixel, player_height_in_pixels, player_height_in_meters)

        # convert to mini court coordinates
        mini_court_x_distance_pixels = self.meter_to_pixel(distance_from_keypoint_x_meter)
        mini_court_y_distance_pixels = self.meter_to_pixel(distance_from_keypoint_y_meter)

        closest_mini_court_keypoint = (self.drawing_keypoints[closest_keypoint_index*2], self.drawing_keypoints[closest_keypoint_index*2+1])

        mini_court_player_position = (closest_mini_court_keypoint[0] + mini_court_x_distance_pixels, closest_mini_court_keypoint[1] + mini_court_y_distance_pixels)

        return mini_court_player_position


    def meter_to_pixel(self, meter):
        return convert_meter_to_pixel(meter, self.court_drawing_width, constants.DOUBLE_LINE_WIDTH)

    def set_court_drawing_keypoints(self):
        drawing_keypoints = [0]*28

        # point 0 (Top-left baseline)
        drawing_keypoints[0], drawing_keypoints[1] = int(self.court_start_x), int(self.court_start_y)

        # point 1 (Top-right baseline)
        drawing_keypoints[2], drawing_keypoints[3] = int(self.court_start_x) + self.meter_to_pixel(constants.DOUBLE_LINE_WIDTH), int(self.court_start_y)

        # point 2 (Bottom-left baseline)
        drawing_keypoints[4], drawing_keypoints[5] = int(self.court_start_x), int(self.court_start_y) + self.meter_to_pixel(constants.HALF_COURT_LINE_HEIGHT*2)

        # point 3 (Bottom-right baseline)
        drawing_keypoints[6], drawing_keypoints[7] = drawing_keypoints[0] + self.meter_to_pixel(constants.DOUBLE_LINE_WIDTH), drawing_keypoints[5]

        # point 4 (Top-left singles)
        drawing_keypoints[8] = drawing_keypoints[0] + self.meter_to_pixel(constants.DOUBLE_ALLY_DIFFERENCE)
        drawing_keypoints[9] = drawing_keypoints[1]

        # point 5 (Bottom-left singles)
        drawing_keypoints[10] = drawing_keypoints[4] + self.meter_to_pixel(constants.DOUBLE_ALLY_DIFFERENCE)
        drawing_keypoints[11] = drawing_keypoints[5]

        # point 6 (Top-right singles)
        drawing_keypoints[12] = drawing_keypoints[2] - self.meter_to_pixel(constants.DOUBLE_ALLY_DIFFERENCE)
        drawing_keypoints[13] = drawing_keypoints[3] 

        # point 7 (Bottom-right singles)
        drawing_keypoints[14] = drawing_keypoints[6] - self.meter_to_pixel(constants.DOUBLE_ALLY_DIFFERENCE)
        drawing_keypoints[15] = drawing_keypoints[7]

        # point 8 (Top service line left)
        drawing_keypoints[16] = drawing_keypoints[8] 
        drawing_keypoints[17] = drawing_keypoints[9] + self.meter_to_pixel(constants.NO_MANS_LAND_HEIGHT)

        # point 9 (Top service line right)
        drawing_keypoints[18] = drawing_keypoints[16] + self.meter_to_pixel(constants.SINGLE_LINE_WIDTH)
        drawing_keypoints[19] = drawing_keypoints[17]

        # point 10 (Bottom service line left)
        drawing_keypoints[20] = drawing_keypoints[10] 
        drawing_keypoints[21] = drawing_keypoints[11] - self.meter_to_pixel(constants.NO_MANS_LAND_HEIGHT)

        # point 11 (Bottom service line right)
        drawing_keypoints[22] = drawing_keypoints[20] +  self.meter_to_pixel(constants.SINGLE_LINE_WIDTH)
        drawing_keypoints[23] = drawing_keypoints[21]

        # point 12 (Net left)
        drawing_keypoints[24] = int((drawing_keypoints[16] + drawing_keypoints[18])/2)
        drawing_keypoints[25] = drawing_keypoints[17]

        # point 13 (Net right)
        drawing_keypoints[26] = int((drawing_keypoints[20] + drawing_keypoints[22])/2)
        drawing_keypoints[27] = drawing_keypoints[21]

        self.drawing_keypoints = drawing_keypoints

    def set_court_lines(self):
        self.lines = [
            (0, 2),
            (4, 5),
            (6, 7),
            (1, 3),

            (0, 1),
            (8, 9),
            (10, 11),
            (2, 3)
        ]

    def set_mini_court_positions(self):
        self.court_start_x = self.start_x + self.padding_court
        self.court_start_y = self.start_y + self.padding_court
        self.court_end_x = self.end_x - self.padding_court
        self.court_end_y = self.end_y - self.padding_court
        self.court_drawing_width = self.court_end_x - self.court_start_x

    def set_canvas_background_box_position(self, frame):
        frame = frame.copy()

        self.end_x = frame.shape[1] - self.buffer
        self.end_y = self.buffer + self.drawing_rectangle_height
        self.start_x = self.end_x - self.drawing_rectangle_width
        self.start_y = self.buffer

    def draw_background_rectangle(self, frame):
        shapes = np.zeros_like(frame, np.uint8)

        cv2.rectangle(shapes, (self.start_x, self.start_y), (self.end_x, self.end_y), (255, 255, 255), cv2.FILLED)
        out = frame.copy()
        alpha = 0.5
        mask = shapes.astype(bool)
        out[mask] = cv2.addWeighted(frame, alpha, shapes, 1 - alpha, 0)[mask]
        return out
    
    def draw_court(self, frame):
        keypoints = self.drawing_keypoints

        for i in range(0, len(keypoints), 2):
            x, y = int(keypoints[i]), int(keypoints[i+1])
            cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)

        for line in self.lines:
            start_point = (int(self.drawing_keypoints[line[0]*2]), int(self.drawing_keypoints[line[0]*2+1]))
            end_point = (int(self.drawing_keypoints[line[1]*2]), int(self.drawing_keypoints[line[1]*2+1]))
            cv2.line(frame, start_point, end_point, (0, 0, 0), 2)

        # Draw net line
        x1 = int(self.drawing_keypoints[0])
        y1 = int((self.drawing_keypoints[1] + self.drawing_keypoints[5])//2)
        x2 = int(self.drawing_keypoints[2])
        y2 = y1

        cv2.line(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)

        return frame
    
    def draw_mini_court(self, frames):
        output_video_frames = []

        for frame in frames:
            frame = self.draw_background_rectangle(frame)
            frame = self.draw_court(frame)
            output_video_frames.append(frame)

        return output_video_frames
    
    def get_start_point_of_mini_court(self):
        return (self.court_start_x, self.court_start_y)
    
    def get_width_of_mini_court(self):
        return self.court_drawing_width
    
    def get_court_drawing_keypoints(self):
        return self.drawing_keypoints
    
    def convert_bbox_to_mini_court_coordinates(self, player_detections, ball_detections, original_court_keypoints):
        output_player_boxes = []
        output_ball_boxes = []

        max_player_heights = {}
        player_heights = {
            1: constants.PLAYER_1_HEIGHT_METERS,
            2: constants.PLAYER_2_HEIGHT_METERS
        }

        for frame_num, frame in enumerate(player_detections):
            mini_court_ball_positions = None

            # Safe ball detection access
            ball_box = None
            ball_position = None
            closest_player_id_to_ball = None
            
            if frame_num < len(ball_detections) and 1 in ball_detections[frame_num]:
                ball_box = ball_detections[frame_num][1]
                # Check if ball_box is valid (not empty list and has 4 coordinates)
                if ball_box is not None and len(ball_box) == 4:
                    ball_position = get_center_of_bbox(ball_box)
                    if len(frame) > 0:  # Only if there are players in the frame
                        closest_player_id_to_ball = min(frame.keys(), key=lambda x: measure_distance(ball_position, get_center_of_bbox(frame[x])))

            output_player_boxes_dict = {}

            for track_id, bbox in frame.items():
                foot_position = get_foot_position(bbox)

                # Use baseline corners as reference points (keypoints 0, 1, 2, 3)
                closest_keypoint_index = get_closest_keypoint_index(foot_position, original_court_keypoints, [0, 1, 2, 3])
                closest_keypoint = (original_court_keypoints[closest_keypoint_index*2], original_court_keypoints[closest_keypoint_index*2+1])

                # get height of player
                height = get_height_of_bbox(bbox)
                if track_id not in max_player_heights:
                    max_player_heights[track_id] = height
                else:
                    max_player_heights[track_id] = max(height, max_player_heights[track_id])                

                max_player_height_in_pixels = max_player_heights[track_id]

                mini_court_player_position = self.get_mini_court_coordinates(
                    foot_position, 
                    closest_keypoint, 
                    closest_keypoint_index, 
                    max_player_height_in_pixels, 
                    player_heights[track_id]
                )
                output_player_boxes_dict[track_id] = mini_court_player_position

            # Calculate ball position AFTER processing all players
            # This ensures we have max_player_heights populated
            if ball_position is not None and closest_player_id_to_ball is not None:
                # Use the bottom of the ball box as ground position
                ball_ground_position = (int((ball_box[0] + ball_box[2])/2), int(ball_box[3]))
                
                closest_ball_keypoint_index = get_closest_keypoint_index(
                    ball_ground_position, 
                    original_court_keypoints, 
                    [0, 1, 2, 3]
                )
                closest_ball_keypoint = (
                    original_court_keypoints[closest_ball_keypoint_index*2], 
                    original_court_keypoints[closest_ball_keypoint_index*2+1]
                )
                
                # Use the closest player's max height for reference
                if closest_player_id_to_ball in max_player_heights:
                    mini_court_ball_positions = self.get_mini_court_coordinates(
                        ball_ground_position,
                        closest_ball_keypoint, 
                        closest_ball_keypoint_index, 
                        max_player_heights[closest_player_id_to_ball], 
                        player_heights[closest_player_id_to_ball]
                    )

            output_ball_boxes.append({1: mini_court_ball_positions})
            output_player_boxes.append(output_player_boxes_dict)

        return output_player_boxes, output_ball_boxes

    def draw_points_on_mini_court(self, frames, positions, color=(0, 255, 0)):
        for frame_num, frame in enumerate(frames):
            for _, position in positions[frame_num].items():
                if position is not None:
                    x, y = position
                    x, y = int(x), int(y)
                    cv2.circle(frame, (x, y), 5, color, -1)

        return frames