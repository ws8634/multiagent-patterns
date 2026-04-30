"""
CLI单元测试
"""
import json
import os
import sys
import tempfile
import unittest
from io import StringIO
from unittest.mock import patch

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from mamodes.cli import (
    main,
    run_mode,
    get_pattern,
    parse_scenario_file,
    validate_scenario,
    CLIError,
    VALID_MODES
)
from mamodes.patterns.cooperation import CooperationPattern
from mamodes.patterns.hierarchy import HierarchyPattern
from mamodes.patterns.competition import CompetitionPattern
from mamodes.reporter import ReportGenerator


class TestCLIValidation(unittest.TestCase):
    """CLI验证测试"""
    
    def test_validate_scenario_valid(self):
        """测试有效场景验证"""
        valid_scenario = {
            "name": "test_scenario",
            "description": "test description",
            "mode": "cooperation"
        }
        result = validate_scenario(valid_scenario)
        self.assertTrue(result["valid"])
        self.assertEqual(result["missing_fields"], [])
    
    def test_validate_scenario_missing_fields(self):
        """测试缺少字段的场景验证"""
        invalid_scenario = {
            "name": "test"
        }
        result = validate_scenario(invalid_scenario)
        self.assertFalse(result["valid"])
        self.assertIn("description", result["missing_fields"])
        self.assertIn("mode", result["missing_fields"])


class TestModePatterns(unittest.TestCase):
    """模式测试"""
    
    def test_get_pattern_valid(self):
        """测试获取有效模式"""
        self.assertIsInstance(get_pattern("cooperation"), CooperationPattern)
        self.assertIsInstance(get_pattern("hierarchy"), HierarchyPattern)
        self.assertIsInstance(get_pattern("competition"), CompetitionPattern)
    
    def test_get_pattern_invalid(self):
        """测试获取无效模式"""
        with self.assertRaises(CLIError) as context:
            get_pattern("invalid_mode")
        self.assertEqual(context.exception.exit_code, 2)
        self.assertIn("无效的模式", str(context.exception))


class TestPatternBasicPaths(unittest.TestCase):
    """三种模式基本路径测试"""
    
    def setUp(self):
        self.cooperation = CooperationPattern()
        self.hierarchy = HierarchyPattern()
        self.competition = CompetitionPattern()
        
        self.test_scenario = {
            "name": "test_scenario",
            "description": "Test description",
            "mode": "cooperation",
            "business_context": "Test context",
            "goals": ["Goal 1", "Goal 2"],
            "constraints": ["Constraint 1"]
        }
    
    def test_cooperation_result_dict(self):
        """测试分工协作模式结果字典"""
        result = self.cooperation.to_result_dict(self.test_scenario)
        
        self.assertEqual(result["mode"], "cooperation")
        self.assertEqual(result["scenario_name"], "test_scenario")
        
        self.assertIn("applicable_scenarios", result)
        self.assertIsInstance(result["applicable_scenarios"], list)
        
        self.assertIn("task_tree", result)
        self.assertIn("root", result["task_tree"])
        self.assertIn("description", result["task_tree"])
        
        self.assertIn("communication_protocol", result)
        self.assertIn("message_types", result["communication_protocol"])
        self.assertIn("sequence_diagram", result["communication_protocol"])
        self.assertIn("retry_policy", result["communication_protocol"])
        self.assertIn("fallback_paths", result["communication_protocol"])
        
        self.assertIn("simulation", result)
        self.assertIn("events", result["simulation"])
        self.assertIn("agent_roles", result["simulation"])
        self.assertIn("total_steps", result["simulation"])
        
        self.assertIn("final_summary", result)
        self.assertIsInstance(result["final_summary"], str)
    
    def test_hierarchy_result_dict(self):
        """测试层级管控模式结果字典"""
        result = self.hierarchy.to_result_dict(self.test_scenario)
        
        self.assertEqual(result["mode"], "hierarchy")
        self.assertEqual(result["scenario_name"], "test_scenario")
        self.assertIn("applicable_scenarios", result)
        self.assertIn("task_tree", result)
        self.assertIn("communication_protocol", result)
        self.assertIn("simulation", result)
        self.assertIn("final_summary", result)
    
    def test_competition_result_dict(self):
        """测试竞争博弈模式结果字典"""
        result = self.competition.to_result_dict(self.test_scenario)
        
        self.assertEqual(result["mode"], "competition")
        self.assertEqual(result["scenario_name"], "test_scenario")
        self.assertIn("applicable_scenarios", result)
        self.assertIn("task_tree", result)
        self.assertIn("communication_protocol", result)
        self.assertIn("simulation", result)
        self.assertIn("final_summary", result)
    
    def test_report_generation_consistent(self):
        """测试报告生成一致性（多次运行输出相同）"""
        result = self.cooperation.to_result_dict(self.test_scenario)
        
        report1 = ReportGenerator.generate_report(result)
        report2 = ReportGenerator.generate_report(result)
        
        self.assertEqual(report1, report2)
    
    def test_json_export_contains_all_fields(self):
        """测试JSON导出包含所有必需字段"""
        result = self.cooperation.to_result_dict(self.test_scenario)
        
        required_fields = [
            "mode",
            "scenario_name",
            "applicable_scenarios",
            "task_tree",
            "communication_protocol",
            "simulation",
            "final_summary"
        ]
        
        for field in required_fields:
            self.assertIn(field, result, f"JSON缺少必需字段: {field}")


class TestErrorPaths(unittest.TestCase):
    """错误路径测试"""
    
    def test_invalid_mode_error(self):
        """测试非法mode错误"""
        with patch('sys.stderr', new_callable=StringIO):
            with self.assertRaises(SystemExit) as context:
                main(['--mode', 'invalid_mode'])
        
        self.assertEqual(context.exception.code, 2)
    
    def test_parse_scenario_file_not_exists(self):
        """测试场景文件不存在错误"""
        with self.assertRaises(CLIError) as context:
            parse_scenario_file("/nonexistent/path/file.json")
        
        self.assertEqual(context.exception.exit_code, 3)
        self.assertIn("不存在", str(context.exception))
    
    def test_parse_scenario_file_invalid_json(self):
        """测试损坏的JSON场景文件"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("{invalid json content")
            temp_path = f.name
        
        try:
            with self.assertRaises(CLIError) as context:
                parse_scenario_file(temp_path)
            
            self.assertEqual(context.exception.exit_code, 4)
        finally:
            os.unlink(temp_path)
    
    def test_run_mode_invalid_mode(self):
        """测试运行时传入无效模式"""
        with patch('sys.stderr', new_callable=StringIO):
            exit_code = run_mode("invalid_mode", scenario_name="test")
        
        self.assertNotEqual(exit_code, 0)


class TestFileOperations(unittest.TestCase):
    """文件操作测试"""
    
    def test_json_export(self):
        """测试JSON导出功能"""
        pattern = CooperationPattern()
        scenario = {
            "name": "test_export",
            "description": "Test export",
            "mode": "cooperation",
            "business_context": "test",
            "goals": ["test"],
            "constraints": []
        }
        
        result = pattern.to_result_dict(scenario)
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        
        try:
            ReportGenerator.export_json(result, temp_path)
            
            with open(temp_path, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
            
            self.assertEqual(loaded["mode"], "cooperation")
            self.assertEqual(loaded["scenario_name"], "test_export")
            self.assertIn("task_tree", loaded)
            self.assertIn("simulation", loaded)
        finally:
            os.unlink(temp_path)
    
    def test_parse_plain_text_file(self):
        """测试解析纯文本场景文件"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("This is a plain text scenario description.")
            temp_path = f.name
        
        try:
            scenario = parse_scenario_file(temp_path)
            
            self.assertEqual(scenario["name"], os.path.basename(temp_path))
            self.assertIn("description", scenario)
            self.assertIn("mode", scenario)
            self.assertIn("goals", scenario)
        finally:
            os.unlink(temp_path)


class TestOutputConsistency(unittest.TestCase):
    """输出一致性测试"""
    
    def test_same_input_same_output(self):
        """测试相同输入产生相同输出"""
        scenario = {
            "name": "consistency_test",
            "description": "Test consistency",
            "mode": "cooperation",
            "business_context": "test",
            "goals": ["goal1"],
            "constraints": []
        }
        
        pattern = CooperationPattern()
        
        result1 = pattern.to_result_dict(scenario)
        result2 = pattern.to_result_dict(scenario)
        
        events1 = result1["simulation"]["events"]
        events2 = result2["simulation"]["events"]
        
        self.assertEqual(len(events1), len(events2))
        
        for e1, e2 in zip(events1, events2):
            self.assertEqual(e1["timestamp"], e2["timestamp"])
            self.assertEqual(e1["event_type"], e2["event_type"])
            self.assertEqual(e1["sender"], e2["sender"])
            self.assertEqual(e1["receiver"], e2["receiver"])
            self.assertEqual(e1["message"], e2["message"])


class TestScenarioFileParsing(unittest.TestCase):
    """场景文件解析测试"""
    
    def test_valid_json_scenario(self):
        """测试有效JSON场景文件"""
        valid_json = {
            "name": "custom_scenario",
            "description": "A custom scenario",
            "mode": "cooperation",
            "business_context": "Test context",
            "goals": ["Goal A", "Goal B"],
            "constraints": ["Constraint X"]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(valid_json, f)
            temp_path = f.name
        
        try:
            parsed = parse_scenario_file(temp_path)
            
            self.assertEqual(parsed["name"], "custom_scenario")
            self.assertEqual(parsed["description"], "A custom scenario")
            self.assertEqual(parsed["mode"], "cooperation")
        finally:
            os.unlink(temp_path)
    
    def test_json_missing_required_fields(self):
        """测试JSON缺少必需字段"""
        invalid_json = {
            "name": "incomplete"
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(invalid_json, f)
            temp_path = f.name
        
        try:
            with self.assertRaises(CLIError) as context:
                parse_scenario_file(temp_path)
            
            self.assertEqual(context.exception.exit_code, 4)
            self.assertIn("缺少必需字段", str(context.exception))
        finally:
            os.unlink(temp_path)


if __name__ == '__main__':
    unittest.main(verbosity=2)
