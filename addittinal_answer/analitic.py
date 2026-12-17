import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

df = pd.read_csv(r'D:/Documents/layered_todo1/layered_todo/tg_bot/addittinal_answer/dataset/Trains schedule.csv', index_col=0)
print('Размер:', df.shape)
print(df.dtypes)
print('\nПропуски:')
print(df.isnull().sum())

df['departure_dt'] = pd.to_datetime(df['departure'], format='%H:%M:%S', errors='coerce')
df['dep_hour'] = df['departure_dt'].dt.hour
df['dep_minute'] = df['departure_dt'].dt.minute
df['dep_decimal'] = df['dep_hour'] + df['dep_minute'] / 60

df_clean = df.dropna(subset=['departure_dt']).copy()
print(f'\nСтрок после удаления пропусков departure: {len(df_clean)} из {len(df)}')

df_clean['train_num_str'] = df_clean['train_number'].astype(str).str.split('-').str[0].str.strip()
df_clean['train_num_int'] = pd.to_numeric(df_clean['train_num_str'], errors='coerce')

CATEGORY_MAP = {
    '0': 'Special',
    '1': 'Long-distance',
    '2': 'Superfast',
    '3': 'Local/MEMU',
    '4': 'EMU',
    '5': 'Passenger',
    '6': 'MEMU/DEMU',
}

def classify(train_num_str):
    if not train_num_str or train_num_str == 'nan':
        return 'Unknown'
    s = train_num_str.zfill(5)
    return CATEGORY_MAP.get(s[0], 'Other')

df_clean['train_category'] = df_clean['train_num_str'].apply(classify)

def time_period(h):
    if 0 <= h < 6:   return 'Night (00–06)'
    if 6 <= h < 12:  return 'Morning (06–12)'
    if 12 <= h < 18: return 'Afternoon (12–18)'
    return 'Evening (18–24)'

df_clean['time_period'] = df_clean['dep_hour'].apply(time_period)

print('\nКатегории поездов:')
print(df_clean['train_category'].value_counts())
print('\nВремя суток:')
print(df_clean['time_period'].value_counts())
print()

observed = df_clean['dep_hour'].value_counts().reindex(range(24), fill_value=0).values
expected = np.full(24, observed.sum() / 24)

chi2, p_value = stats.chisquare(observed, expected)
print(f'χ² = {chi2:.2f}, df = 23, p-value = {p_value:.6g}')
print('Отвергаем H₀' if p_value < 0.05 else 'Не отвергаем H₀')

contingency = pd.crosstab(df_clean['train_category'], df_clean['time_period'])
chi2_ind, p_ind, dof, expected_ind = stats.chi2_contingency(contingency)
print(f'χ² = {chi2_ind:.2f}, df = {dof}, p-value = {p_ind:.6g}')
print('Отвергаем H₀ (зависимость есть)' if p_ind < 0.05 else 'Не отвергаем H₀')

sub = df_clean.dropna(subset=['train_num_int', 'dep_hour'])
rho, p_spear = stats.spearmanr(sub['train_num_int'], sub['dep_hour'])
print(f'Spearman ρ = {rho:.3f}, p-value = {p_spear:.6g}')
print('Корреляция значима' if p_spear < 0.05 else 'Корреляция не значима')
