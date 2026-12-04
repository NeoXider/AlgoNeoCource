using UnityEngine;

namespace Lessons.M5.Y5
{
    public class UpgradeShop : MonoBehaviour
    {
        public Wallet wallet;
        public CrossbowShooter crossbow;
        public DefenceUI gameUI;
        public int basePrice = 10;
        public int priceStep = 5;

        private int damageLevel;
        private int speedLevel;

        // Вызывается один раз при старте сцены
        void Start()
        {
            ApplyUpgrades();
        }

        // Цена следующего уровня: чем выше уровень, тем дороже
        private int GetPrice(int level)
        {
            return basePrice + priceStep * level;
        }

        // Кнопка «Урон»: стрелы бьют сильнее
        public void BuyDamage()
        {
            // Не хватило монет — покупка не состоялась
            if (!wallet.TrySpend(GetPrice(damageLevel)))
            {
                return;
            }

            damageLevel += 1;
            ApplyUpgrades();
        }

        // Кнопка «Скорость»: арбалет стреляет чаще
        public void BuySpeed()
        {
            if (!wallet.TrySpend(GetPrice(speedLevel)))
            {
                return;
            }

            speedLevel += 1;
            ApplyUpgrades();
        }

        // Пересчитывает силу арбалета по уровням и обновляет цены
        private void ApplyUpgrades()
        {
            crossbow.boltDamage = 1 + damageLevel;
            crossbow.shootInterval = 0.5f / (1f + speedLevel * 0.2f);
            gameUI.ShowPrices(GetPrice(damageLevel), GetPrice(speedLevel));
        }
    }
}
