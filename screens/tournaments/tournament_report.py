from ..base_screen import BaseScreen
from datetime import datetime


class TournamentReport(BaseScreen):
    def __init__(self, tournament):
        self.tournament = tournament

    def display(self):
        """Display comprehensive tournament report"""
        print(f"\n{'='*60}")
        print(f"🏆 {self.tournament.name.upper()} TOURNAMENT REPORT")
        print(f"{'='*60}")
        
        # Tournament basic info
        print(f"\n📅 Tournament Details:")
        print(f"   Location: {self.tournament.location}")
        print(f"   Dates: {self.tournament.start_date} to {self.tournament.end_date}")
        print(f"   Time Control: {self.tournament.time_control}")
        print(f"   Total Rounds: {self.tournament.number_of_rounds}")
        print(f"   Current Round: {self.tournament.current_round or 'Not started'}")
        print(f"   Status: {'✅ COMPLETED' if self.tournament.completed else '🔄 IN PROGRESS'}")
        
        # Player rankings
        self._display_player_rankings()
        
        # Round results
        self._display_round_results()
        
        # Tournament summary
        self._display_tournament_summary()

    def _display_player_rankings(self):
        """Display player rankings sorted by points"""
        print(f"\n🏅 PLAYER RANKINGS:")
        print(f"{'Rank':<4} {'Player Name':<25} {'Chess ID':<10} {'Points':<8} {'Club'}")
        print("-" * 65)
        
        rankings = self.tournament.get_player_rankings()
        for i, player in enumerate(rankings, 1):
            points = self.tournament.get_player_points(player)
            # Try to find which club the player belongs to
            club_name = self._find_player_club(player)
            print(f"{i:<4} {player.name:<25} {player.chess_id:<10} {points:<8} {club_name}")

    def _display_round_results(self):
        """Display all rounds and match results"""
        print(f"\n📊 ROUND RESULTS:")
        
        if not self.tournament.rounds:
            print("   No rounds have been played yet.")
            return
            
        for round_num, round_obj in enumerate(self.tournament.rounds, 1):
            print(f"\n   Round {round_num} - {round_obj.name}")
            print(f"   Started: {round_obj.start_datetime}")
            if round_obj.end_datetime:
                print(f"   Ended: {round_obj.end_datetime}")
            
            if not round_obj.matches:
                print("   No matches in this round.")
                continue
                
            print("   Matches:")
            for match_num, match in enumerate(round_obj.matches, 1):
                result_str = self._format_match_result(match)
                print(f"     {match_num}. {match.player1.name} vs {match.player2.name}: {result_str}")

    def _display_tournament_summary(self):
        """Display tournament summary statistics"""
        print(f"\n📈 TOURNAMENT SUMMARY:")
        print(f"   Total Players: {len(self.tournament.players)}")
        print(f"   Rounds Completed: {len(self.tournament.rounds)}")
        
        if self.tournament.rounds:
            total_matches = sum(len(round_obj.matches) for round_obj in self.tournament.rounds)
            completed_matches = 0
            draws = 0
            
            for round_obj in self.tournament.rounds:
                for match in round_obj.matches:
                    if match.score1 > 0 or match.score2 > 0:  # Match has been played
                        completed_matches += 1
                        if match.score1 == match.score2:  # Draw
                            draws += 1
            
            print(f"   Total Matches: {total_matches}")
            print(f"   Completed Matches: {completed_matches}")
            print(f"   Draws: {draws}")
            
            if completed_matches > 0:
                print(f"   Draw Rate: {(draws/completed_matches)*100:.1f}%")

    def _find_player_club(self, player):
        """Find which club a player belongs to"""
        try:
            from models.club_manager import ClubManager
            club_manager = ClubManager()
            
            for club in club_manager.clubs:
                if player in club.players:
                    return club.name
            return "Unknown"
        except Exception:
            return "Unknown"

    def _format_match_result(self, match):
        """Format match result for display"""
        if match.score1 == match.score2 and match.score1 > 0:
            return f"{match.score1}-{match.score2} (Draw)"
        elif match.score1 > match.score2:
            return f"{match.score1}-{match.score2} ({match.player1.name} wins)"
        elif match.score2 > match.score1:
            return f"{match.score1}-{match.score2} ({match.player2.name} wins)"
        else:
            return f"{match.score1}-{match.score2} (Not played)"

    def get_command(self):
        """Handle user input for report options"""
        print(f"\n{'='*60}")
        print("Report Options:")
        print("1. Save report to file")
        print("2. Generate HTML report")
        print("3. Back to tournament view")
        
        choice = self.input_string("Your choice (1-3)")
        
        if choice == "1":
            self._save_report_to_file()
        elif choice == "2":
            self._generate_html_report()
        elif choice == "3":
            pass  # Will return to tournament view
        else:
            print("Invalid choice")
        
        from commands import NoopCmd
        _ = input("Press Enter to continue...")
        return NoopCmd("tournament-view", tournament=self.tournament)

    def _save_report_to_file(self):
        """Save tournament report to a text file"""
        try:
            import os
            os.makedirs("reports", exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"reports/{self.tournament.name.replace(' ', '_')}_{timestamp}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                # Redirect print output to file
                import sys
                original_stdout = sys.stdout
                sys.stdout = f
                
                try:
                    self.display()
                finally:
                    sys.stdout = original_stdout
            
            print(f"✅ Report saved to: {filename}")
            
        except Exception as e:
            print(f"❌ Could not save report: {e}")

    def _generate_html_report(self):
        """Generate HTML report using Jinja2"""
        try:
            from jinja2 import Template
            import os
            
            # Create reports directory if it doesn't exist
            os.makedirs("reports", exist_ok=True)
            
            # HTML template
            html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ tournament.name }} - Tournament Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; text-align: center; border-bottom: 3px solid #3498db; padding-bottom: 10px; }
        h2 { color: #34495e; border-left: 4px solid #3498db; padding-left: 10px; }
        table { width: 100%; border-collapse: collapse; margin: 15px 0; }
        th, td { padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #3498db; color: white; }
        tr:nth-child(even) { background-color: #f2f2f2; }
        .status { padding: 5px 10px; border-radius: 4px; font-weight: bold; }
        .completed { background-color: #d4edda; color: #155724; }
        .in-progress { background-color: #fff3cd; color: #856404; }
        .round-section { margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }
        .match { margin: 5px 0; padding: 8px; background-color: #f8f9fa; border-left: 3px solid #3498db; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏆 {{ tournament.name }} Tournament Report</h1>
        
        <h2>📅 Tournament Details</h2>
        <table>
            <tr><td><strong>Location:</strong></td><td>{{ tournament.location }}</td></tr>
            <tr><td><strong>Dates:</strong></td><td>{{ tournament.start_date }} to {{ tournament.end_date }}</td></tr>
            <tr><td><strong>Time Control:</strong></td><td>{{ tournament.time_control }}</td></tr>
            <tr><td><strong>Total Rounds:</strong></td><td>{{ tournament.number_of_rounds }}</td></tr>
            <tr><td><strong>Current Round:</strong></td><td>{{ tournament.current_round or 'Not started' }}</td></tr>
            <tr><td><strong>Status:</strong></td><td><span class="status {{ 'completed' if tournament.completed else 'in-progress' }}">{{ 'COMPLETED' if tournament.completed else 'IN PROGRESS' }}</span></td></tr>
        </table>
        
        <h2>🏅 Player Rankings</h2>
        <table>
            <tr><th>Rank</th><th>Player Name</th><th>Chess ID</th><th>Points</th><th>Club</th></tr>
            {% for player in rankings %}
            <tr>
                <td>{{ loop.index }}</td>
                <td>{{ player.name }}</td>
                <td>{{ player.chess_id }}</td>
                <td>{{ tournament.get_player_points(player) }}</td>
                <td>{{ find_player_club(player) }}</td>
            </tr>
            {% endfor %}
        </table>
        
        <h2>📊 Round Results</h2>
        {% if tournament.rounds %}
            {% for round_obj in tournament.rounds %}
            <div class="round-section">
                <h3>Round {{ loop.index }} - {{ round_obj.name }}</h3>
                <p><strong>Started:</strong> {{ round_obj.start_datetime }}</p>
                {% if round_obj.end_datetime %}<p><strong>Ended:</strong> {{ round_obj.end_datetime }}</p>{% endif %}
                
                {% if round_obj.matches %}
                <h4>Matches:</h4>
                {% for match in round_obj.matches %}
                <div class="match">
                    <strong>{{ match.player1.name }}</strong> vs <strong>{{ match.player2.name }}</strong>: 
                    {{ format_match_result(match) }}
                </div>
                {% endfor %}
                {% else %}
                <p>No matches in this round.</p>
                {% endif %}
            </div>
            {% endfor %}
        {% else %}
        <p>No rounds have been played yet.</p>
        {% endif %}
        
        <h2>📈 Tournament Summary</h2>
        <table>
            <tr><td><strong>Total Players:</strong></td><td>{{ tournament.players|length }}</td></tr>
            <tr><td><strong>Rounds Completed:</strong></td><td>{{ tournament.rounds|length }}</td></tr>
            {% if tournament.rounds %}
            <tr><td><strong>Total Matches:</strong></td><td>{{ total_matches }}</td></tr>
            <tr><td><strong>Completed Matches:</strong></td><td>{{ completed_matches }}</td></tr>
            <tr><td><strong>Draws:</strong></td><td>{{ draws }}</td></tr>
            {% if completed_matches > 0 %}<tr><td><strong>Draw Rate:</strong></td><td>{{ "%.1f"|format((draws/completed_matches)*100) }}%</td></tr>{% endif %}
            {% endif %}
        </table>
        
        <p style="text-align: center; margin-top: 30px; color: #7f8c8d;">
            Report generated on {{ timestamp }}
        </p>
    </div>
</body>
</html>
            """
            
            # Prepare template data
            rankings = self.tournament.get_player_rankings()
            total_matches = sum(len(round_obj.matches) for round_obj in self.tournament.rounds)
            completed_matches = 0
            draws = 0
            
            for round_obj in self.tournament.rounds:
                for match in round_obj.matches:
                    if match.score1 > 0 or match.score2 > 0:
                        completed_matches += 1
                        if match.score1 == match.score2:
                            draws += 1
            
            template = Template(html_template)
            html_content = template.render(
                tournament=self.tournament,
                rankings=rankings,
                total_matches=total_matches,
                completed_matches=completed_matches,
                draws=draws,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                find_player_club=self._find_player_club,
                format_match_result=self._format_match_result
            )
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"reports/{self.tournament.name.replace(' ', '_')}_{timestamp}.html"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print(f"✅ HTML report generated: {filename}")
            print(f"🌐 Open {filename} in your browser to view the report")
            
        except ImportError:
            print("❌ Jinja2 not available. Install with: pip install Jinja2")
        except Exception as e:
            print(f"❌ Could not generate HTML report: {e}")