from typing import List, Tuple, Dict
import math


class RoomLightingOptimizer:
    def __init__(self, room_width: float, room_length: float, room_height: float,
                 bulb_lumens: float, dropoff_rate: float, min_lumens: float):
        self.room_width = room_width
        self.room_length = room_length
        self.room_height = room_height
        self.bulb_lumens = bulb_lumens
        self.dropoff_rate = dropoff_rate
        self.min_lumens = min_lumens
        
    def calculate_distance(self, bulb_pos: Tuple[float, float], 
                          point: Tuple[float, float, float]) -> float:
        dx = bulb_pos[0] - point[0]
        dy = bulb_pos[1] - point[1]
        dz = self.room_height - point[2]
        return math.sqrt(dx**2 + dy**2 + dz**2)
    
    def calculate_lumens_at_point(self, bulb_positions: List[Tuple[float, float]], 
                                 point: Tuple[float, float, float]) -> float:
        total_lumens = 0
        for bulb_pos in bulb_positions:
            distance = self.calculate_distance(bulb_pos, point)
            lumens = self.bulb_lumens - self.dropoff_rate * distance
            total_lumens += max(0, lumens)
        return total_lumens
    
    def find_critical_points(self) -> List[Tuple[float, float, float]]:
        critical_points = []
        
        for x in [0, self.room_width]:
            for y in [0, self.room_length]:
                critical_points.append((x, y, 0))
        
        critical_points.extend([
            (self.room_width/2, 0, 0),
            (self.room_width/2, self.room_length, 0),
            (0, self.room_length/2, 0),
            (self.room_width, self.room_length/2, 0),
            (self.room_width/2, self.room_length/2, 0)
        ])
        
        return critical_points
    
    def lighting_coverage(self, bulb_positions: List[Tuple[float, float]], 
                                 sample_density: int = 20) -> Dict:
        critical_points = self.find_critical_points()
        min_lumens_critical = float('inf')
        worst_critical_point = None
        
        for point in critical_points:
            lumens = self.calculate_lumens_at_point(bulb_positions, point)
            if lumens < min_lumens_critical:
                min_lumens_critical = lumens
                worst_critical_point = point
        
        min_lumens_overall = float('inf')
        worst_point = None
        
        for i in range(sample_density):
            for j in range(sample_density):
                x = i * self.room_width / (sample_density - 1)
                y = j * self.room_length / (sample_density - 1)
                point = (x, y, 0)
                lumens = self.calculate_lumens_at_point(bulb_positions, point)
                if lumens < min_lumens_overall:
                    min_lumens_overall = lumens
                    worst_point = point
        
        return {
            'meets_requirement': min_lumens_overall >= self.min_lumens,
            'min_lumens_overall': min_lumens_overall,
            'worst_point': worst_point,
            'min_lumens_critical': min_lumens_critical,
            'worst_critical_point': worst_critical_point,
            'num_bulbs': len(bulb_positions)
        }
    
    def find_min_bulbs_center(self) -> Dict:
        center_x = self.room_width / 2
        center_y = self.room_length / 2
        
        max_distance = self.calculate_distance(
            (center_x, center_y), 
            (0, 0, 0)
        )
        
        def lumens_at_farthest(n_bulbs):
            return n_bulbs * (self.bulb_lumens - self.dropoff_rate * max_distance)
        
        n_bulbs = 1
        while lumens_at_farthest(n_bulbs) < self.min_lumens:
            n_bulbs += 1
        
        bulb_positions = [(center_x, center_y) for _ in range(n_bulbs)]
        
        verification = self.lighting_coverage(bulb_positions)
        
        return {
            'bulb_positions': bulb_positions,
            'max_distance': max_distance,
            'lumens_at_farthest': lumens_at_farthest(n_bulbs),
            **verification
        }
    



def main():
    print("Room Lighting Calculator")
    print("-" * 25)
    
    room_width = float(input("Room width (ft): "))
    room_length = float(input("Room length (ft): "))
    room_height = float(input("Room height (ft): "))
    bulb_lumens = float(input("Bulb lumens at source: "))
    dropoff_rate = float(input("Dropoff rate (lumens/ft): "))
    min_lumens = float(input("Minimum required lumens: "))
    
    optimizer = RoomLightingOptimizer(
        room_width, room_length, room_height,
        bulb_lumens, dropoff_rate, min_lumens
    )
    
    result = optimizer.find_min_bulbs_center()
    
    print("\nResults:")
    print(f"Bulbs needed: {result['num_bulbs']}")
    print(f"Min lumens achieved: {result['min_lumens_overall']:.1f}")
    print(f"Meets requirement: {result['meets_requirement']}")


if __name__ == "__main__":
    main()
