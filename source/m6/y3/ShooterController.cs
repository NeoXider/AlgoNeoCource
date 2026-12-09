using UnityEngine;
using UnityEngine.SceneManagement;

namespace Lessons.M6.Y3
{
    public class ShooterController : MonoBehaviour
    {
        public static ShooterController instance;

        private int score;

        // Запоминаем себя, как только объект появился
        void Awake()
        {
            instance = this;
        }

        // Вызывается один раз при старте сцены
        void Start()
        {
            // После перезапуска время снова идёт
            Time.timeScale = 1f;
            ShooterUI.instance.ShowScore(score);
        }

        // Начисляет очки за сбитого врага
        public void AddScore(int points)
        {
            score += points;
            ShooterUI.instance.ShowScore(score);
        }

        // Проигрыш: показываем итог и останавливаем время
        public void GameOver()
        {
            ShooterUI.instance.ShowGameOver(score);
            Time.timeScale = 0f;
        }

        // Перезапускает сцену: игра начинается заново
        public void Restart()
        {
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
        }
    }
}
