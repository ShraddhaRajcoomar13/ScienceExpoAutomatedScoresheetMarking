import pandas as pd
from pathlib import Path
import os
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / 'eskom_scoresheet_new'))
import eskom_scoresheet_new.awards as awards
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp:
    tmpd = Path(tmp)
    out = tmpd / 'output'
    out.mkdir()
    pd.DataFrame([
        {"Project Number":"PLA001","School":"Primary Q1","Quintile":"Q1","RaceL1":"Black","RaceL2":None,"GenderL1":"Female","GenderL2":None},
        {"Project Number":"PLA002","School":"Primary Q2","Quintile":"Q2","RaceL1":"Black","RaceL2":None,"GenderL1":"Male","GenderL2":None},
        {"Project Number":"PLA003","School":"Primary Q5","Quintile":"Q5","RaceL1":"Black","RaceL2":None,"GenderL1":"Female","GenderL2":None},
    ]).to_excel(out / 'Master.xlsx', sheet_name='Loadeddata', index=False)
    os.chdir(tmpd)
    lk = awards._load_master_lookup()
    print('lookup keys:', list(lk.keys()))
    for k,v in lk.items():
        print(k, repr(v.get('quintile')))
    recs = [
        awards.ProcessedRecord(project_number='PLA001', final_score=80, grade=5, learner_names='a', school='s', region='r', category='c', introduction_score=0, method_score=0, results_discussion_conclusion_score=0, originality_creativity_value_score=0, written_presentation_score=0, interview_score=0, initial_mark=0, judge_name='j', convener_name='c', ocr_confidence=100.0, image_filename='i', source_folder='B1'),
        awards.ProcessedRecord(project_number='PLA002', final_score=90, grade=5, learner_names='b', school='s', region='r', category='c', introduction_score=0, method_score=0, results_discussion_conclusion_score=0, originality_creativity_value_score=0, written_presentation_score=0, interview_score=0, initial_mark=0, judge_name='j', convener_name='c', ocr_confidence=100.0, image_filename='i', source_folder='B1'),
        awards.ProcessedRecord(project_number='PLA003', final_score=95, grade=5, learner_names='c', school='s', region='r', category='c', introduction_score=0, method_score=0, results_discussion_conclusion_score=0, originality_creativity_value_score=0, written_presentation_score=0, interview_score=0, initial_mark=0, judge_name='j', convener_name='c', ocr_confidence=100.0, image_filename='i', source_folder='B1'),
    ]
    entries = awards._top_quintile_best_performers(recs, {4,5,6,7})
    # For debugging, also print intermediate pool parsing
    from pprint import pprint
    pprint(entries)
