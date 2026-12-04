using UnityEngine;

namespace Lessons.M5.Y4
{
    public class Wallet : MonoBehaviour
    {
        public DefenceUI gameUI;

        private int coins;

        // Вызывается один раз при старте сцены
        void Start()
        {
            gameUI.ShowCoins(coins);
        }

        // Кладёт монеты в кошелёк
        public void AddCoins(int amount)
        {
            coins += amount;
            UpdateCoins();
        }

        // Пытается потратить монеты. Отвечает, получилось ли
        public bool TrySpend(int price)
        {
            // Монет не хватает — ничего не списываем
            if (coins < price)
            {
                return false;
            }

            coins -= price;
            UpdateCoins();
            return true;
        }

        // Монет стало больше или меньше — обновляем надпись
        private void UpdateCoins()
        {
            gameUI.ShowCoins(coins);
        }
    }
}
