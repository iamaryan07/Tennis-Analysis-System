from utils import read_frames, save_video, measure_distance, convert_pixel_to_meter, draw_player_stats
from trackers import PlayerTracker, BallTracker
from court_line_detector import CourtLineDetector
from mini_court import MiniCourt
from copy import deepcopy
import pandas as pd
import cv2
import constants

def main():
    input_path = r'input_videos\input_video.mp4'
    output_path = r'output_videos\output_video.mp4'
    player_model_path = r'yolov8x.pt'
    ball_model_path = r'models\best.pt'
    player_stub_path = r'stubs\player_detection.pkl'
    ball_stub_path = r'stubs\ball_detection.pkl'
    cld_model_path = r'models\keypoints_model_old.pth'

    video_frames = read_frames(input_path)

    player_tracker = PlayerTracker(player_model_path)
    player_detections = player_tracker.detect_frames(video_frames, read_from_stub= True, stub_path= player_stub_path)

    ball_tracker = BallTracker(ball_model_path)
    mini_court = MiniCourt(video_frames[0])
    ball_detections = ball_tracker.detect_frames(video_frames, read_from_stub= True, stub_path= ball_stub_path)
    ball_detections = ball_tracker.interpolate_ball_positions(ball_detections)
    ball_shot_frames = ball_tracker.get_ball_shot_frames(ball_detections)

    court_line_detector = CourtLineDetector(cld_model_path)
    keypoints = court_line_detector.predict(video_frames[0])

    player_detections = player_tracker.choose_and_filter_players(keypoints, player_detections)

    player_mini_court_detections, ball_mini_court_detections = mini_court.convert_bbox_to_mini_court_coordinates(player_detections, ball_detections, keypoints)


    player_stats_data = [{
        'frame_num': 0,
        'player_1_number_of_shots': 0,
        'player_1_total_shot_speed': 0,
        'player_1_last_shot_speed': 0,
        'player_1_total_player_speed': 0,
        'player_1_last_player_speed': 0,

        'player_2_number_of_shots': 0,
        'player_2_total_shot_speed': 0,
        'player_2_last_shot_speed': 0,
        'player_2_total_player_speed': 0,
        'player_2_last_player_speed': 0
    }]

    for ball_shot_ind in range(len(ball_shot_frames)-1):
        start_frame = ball_shot_frames[ball_shot_ind]
        end_frame = ball_shot_frames[ball_shot_ind+1]
        ball_shot_time_in_seconds = (end_frame - start_frame)/24

        # get distance covered by ball
        distance_covered_by_ball_pixel = measure_distance(ball_mini_court_detections[end_frame][1], ball_mini_court_detections[start_frame][1])
        distance_covered_by_ball_meters = convert_pixel_to_meter(distance_covered_by_ball_pixel, mini_court.get_width_of_mini_court(), constants.DOUBLE_LINE_WIDTH)

        # speed of shot in kmph
        speed_of_ball_shot = (distance_covered_by_ball_meters/ball_shot_time_in_seconds) * 3.6

        # player who hit the ball
        player_positions = player_mini_court_detections[start_frame]
        player_shot_ball = min(player_positions.keys(), key= lambda track_id: measure_distance(player_positions[track_id], ball_mini_court_detections[start_frame][1]))

        # opponent player speed
        opponent_player_id = 1 if player_shot_ball == 2 else 2
        distance_covered_by_opponent_pixels = measure_distance(player_mini_court_detections[start_frame][opponent_player_id], player_mini_court_detections[end_frame][opponent_player_id])
        distance_covered_by_opponent_meters = convert_pixel_to_meter(distance_covered_by_opponent_pixels, mini_court.get_width_of_mini_court(), constants.DOUBLE_LINE_WIDTH)

        speed_of_opponent = (distance_covered_by_opponent_meters/ball_shot_time_in_seconds)*3.6

        current_player_stats = deepcopy(player_stats_data[-1])
        current_player_stats['frame_num'] = start_frame
        current_player_stats[f'player_{player_shot_ball}_number_of_shots'] += 1
        current_player_stats[f'player_{player_shot_ball}_total_shot_speed'] += speed_of_ball_shot
        current_player_stats[f'player_{player_shot_ball}_last_shot_speed'] = speed_of_ball_shot

        current_player_stats[f'player_{opponent_player_id}_total_player_speed'] += speed_of_opponent
        current_player_stats[f'player_{opponent_player_id}_last_player_speed'] = speed_of_opponent

        player_stats_data.append(current_player_stats)

    player_stats_data_df = pd.DataFrame(player_stats_data)
    frames_df = pd.DataFrame({'frame_num': list(range(len(video_frames)))})
    player_stats_data_df = pd.merge(frames_df, player_stats_data_df, how= 'left')
    player_stats_data_df = player_stats_data_df.ffill()

    player_stats_data_df['player_1_average_shot_speed'] = player_stats_data_df['player_1_total_shot_speed']/player_stats_data_df['player_1_number_of_shots']
    player_stats_data_df['player_2_average_shot_speed'] = player_stats_data_df['player_2_total_shot_speed']/player_stats_data_df['player_2_number_of_shots']
    player_stats_data_df['player_1_average_player_speed'] = player_stats_data_df['player_1_total_player_speed']/player_stats_data_df['player_2_number_of_shots']
    player_stats_data_df['player_2_average_player_speed'] = player_stats_data_df['player_2_total_player_speed']/player_stats_data_df['player_1_number_of_shots']


    output_video_frames = player_tracker.draw_bbox(video_frames, player_detections)
    output_video_frames = ball_tracker.draw_bbox(output_video_frames, ball_detections)
    output_video_frames = court_line_detector.draw_keypoints_on_video(output_video_frames, keypoints)

    output_video_frames = mini_court.draw_mini_court(output_video_frames)
    output_video_frames = mini_court.draw_points_on_mini_court(output_video_frames, player_mini_court_detections)
    output_video_frames = mini_court.draw_points_on_mini_court(output_video_frames, ball_mini_court_detections, color= (0, 255, 255))

    output_video_frames = draw_player_stats(output_video_frames, player_stats_data_df)


    for i, frame in enumerate(output_video_frames):
        cv2.putText(frame, f'Frame: {i}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    save_video(output_video_frames, output_path)


if __name__ == '__main__':
    main()



# def main():
#     input_path = r'input_videos\input_video.mp4'
#     output_path = r'output_videos\output_video.mp4'
#     player_model_path = r'yolov8x.pt'
#     ball_model_path = r'models\best.pt'
#     player_stub_path = r'stubs\player_detection.pkl'
#     ball_stub_path = r'stubs\ball_detection.pkl'
#     cld_model_path = r'models\keypoints_model_old.pth'

#     video_frames = read_frames(input_path)
#     print(f"Total video frames: {len(video_frames)}")

#     player_tracker = PlayerTracker(player_model_path)
#     player_detections = player_tracker.detect_frames(video_frames, read_from_stub= True, stub_path= player_stub_path)
#     print(f"Player detections: {len(player_detections)}")

#     ball_tracker = BallTracker(ball_model_path)
#     mini_court = MiniCourt(video_frames[0])
#     ball_detections = ball_tracker.detect_frames(video_frames, read_from_stub= True, stub_path= ball_stub_path)
#     print(f"Ball detections (initial): {len(ball_detections)}")
    
#     ball_detections = ball_tracker.interpolate_ball_positions(ball_detections)
#     print(f"Ball detections (after interpolation): {len(ball_detections)}")
    
#     ball_shot_frames = ball_tracker.get_ball_shot_frames(ball_detections)

#     court_line_detector = CourtLineDetector(cld_model_path)
#     keypoints = court_line_detector.predict(video_frames[0])

#     player_detections = player_tracker.choose_and_filter_players(keypoints, player_detections)
#     print(f"Player detections (after filtering): {len(player_detections)}")

#     player_mini_court_detections, ball_mini_court_detections = mini_court.convert_bbox_to_mini_court_coordinates(player_detections, ball_detections, keypoints)
    
#     print(f"Player mini court detections: {len(player_mini_court_detections)}")
#     print(f"Ball mini court detections: {len(ball_mini_court_detections)}")

#     output_video_frames = player_tracker.draw_bbox(video_frames, player_detections)
#     print(f"Output frames after player bbox: {len(output_video_frames)}")
    
#     output_video_frames = ball_tracker.draw_bbox(output_video_frames, ball_detections)
#     print(f"Output frames after ball bbox: {len(output_video_frames)}")
    
#     output_video_frames = mini_court.draw_points_on_mini_court(output_video_frames, player_mini_court_detections)
#     print(f"Output frames after player mini court: {len(output_video_frames)}")
    
#     output_video_frames = mini_court.draw_points_on_mini_court(output_video_frames, ball_mini_court_detections, color= (0, 255, 255))
#     print(f"Output frames after ball mini court: {len(output_video_frames)}")

#     output_video_frames = court_line_detector.draw_keypoints_on_video(output_video_frames, keypoints)

#     output_video_frames = mini_court.draw_mini_court(output_video_frames)

#     for i, frame in enumerate(output_video_frames):
#         cv2.putText(frame, f'Frame: {i}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

#     save_video(output_video_frames, output_path)


# if __name__ == '__main__':
#     main()